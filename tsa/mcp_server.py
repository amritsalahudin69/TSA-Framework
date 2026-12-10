from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .adapters import mcp_tool_manifest
from .knowledge import load_shared_store, search_records
from .state import find_project_state, load_project_state
from .validation import changed_file_dependencies, plan_validation


class MCPError(Exception):
    def __init__(self, code: int, message: str, data: Any = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.data = data


def response(id_value: Any, result: Any = None, error: Any = None) -> dict[str, Any]:
    payload: dict[str, Any] = {"jsonrpc": "2.0", "id": id_value}
    if error is not None:
        payload["error"] = error
    else:
        payload["result"] = result
    return payload


def project_state(project_root: str) -> tuple[Path, dict[str, Any]]:
    root = Path(project_root).expanduser().resolve()
    found = find_project_state(root)
    if found is None:
        raise MCPError(-32004, "project not initialized")
    _, state_file = found
    state = load_project_state(state_file)
    return root, state.to_dict()


def tool_definitions() -> list[dict[str, Any]]:
    manifest = mcp_tool_manifest()
    names = [item["name"] for item in manifest["tools"]]
    properties = {
        "tsa.status": {"project_root": {"type": "string"}},
        "tsa.context.prepare": {
            "project_root": {"type": "string"},
            "task": {"type": "string"},
            "session": {"type": "string"},
            "mode": {"type": "integer", "minimum": 0, "maximum": 4},
        },
        "tsa.knowledge.search": {
            "project_root": {"type": "string"},
            "query": {"type": "string"},
            "limit": {"type": "integer", "minimum": 1, "maximum": 50},
            "shared": {"type": "boolean"},
        },
        "tsa.validate.plan": {
            "project_root": {"type": "string"},
            "changed": {"type": "array", "items": {"type": "string"}},
            "criticality": {"type": "string", "enum": ["low", "normal", "high", "critical"]},
        },
        "tsa.handoff.inspect": {
            "project_root": {"type": "string"},
            "handoff_file": {"type": "string"},
        },
    }
    return [
        {
            "name": name,
            "description": f"TSA read-only or bounded operation: {name}",
            "inputSchema": {
                "type": "object",
                "properties": properties.get(name, {"project_root": {"type": "string"}}),
                "required": ["project_root"],
            },
        }
        for name in names
    ]


def inspect_handoff(project_root: str, handoff_file: str) -> dict[str, Any]:
    root, state = project_state(project_root)
    path = Path(handoff_file).expanduser().resolve()
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise MCPError(-32602, f"malformed handoff: {exc}", {"line": exc.lineno})
    if not isinstance(value, dict):
        raise MCPError(-32602, "handoff must be a JSON object")
    if value.get("project_id") != state["project_id"]:
        raise MCPError(-32003, "foreign-project handoff")
    stale = value.get("state_revision", -1) < state["revision"]
    required = (
        "handoff_schema", "project_id", "source_session_id", "task_id", "goal",
        "task_status", "accepted_decisions", "relevant_files", "validation_status",
        "validation_evidence", "outstanding_blockers", "suggested_next_action",
        "state_revision", "generation_timestamp",
    )
    missing = [key for key in required if key not in value]
    if missing:
        raise MCPError(-32602, "malformed handoff; missing: " + ", ".join(missing))
    return {"ok": True, "foreign_project": False, "stale": stale, "handoff": value}


def call_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(arguments, dict):
        raise MCPError(-32602, "tool arguments must be an object")
    project_root = arguments.get("project_root")
    if not isinstance(project_root, str) or not project_root.strip():
        raise MCPError(-32602, "project_root is required")
    if name in {
        "tsa.session.create", "tsa.task.create", "tsa.task.update",
        "tsa.knowledge.reuse", "tsa.handoff.create",
    }:
        raise MCPError(-32005, "mutation requires explicit agent authorization outside this P5 read-only bridge")

    if name == "tsa.status":
        _, state = project_state(project_root)
        return {
            "ok": True,
            "project_id": state["project_id"],
            "schema_version": state["schema_version"],
            "revision": state["revision"],
            "session_count": len(state["sessions"]),
            "task_count": len(state["tasks"]),
        }
    if name == "tsa.context.prepare":
        root, state = project_state(project_root)
        task = None
        session = None
        task_id = arguments.get("task")
        session_id = arguments.get("session")
        if task_id:
            task = next((item for item in state["tasks"] if item["task_id"] == task_id), None)
            if task is None:
                raise MCPError(-32004, f"task not found: {task_id}")
        if session_id:
            session = next((item for item in state["sessions"] if item["session_id"] == session_id), None)
            if session is None:
                raise MCPError(-32004, f"session not found: {session_id}")
        mode = arguments.get("mode", 3)
        if not isinstance(mode, int) or mode not in range(5):
            raise MCPError(-32602, "mode must be an integer from 0 through 4")
        return {
            "ok": True,
            "project_id": state["project_id"],
            "project_root": str(root),
            "state_revision": state["revision"],
            "mode": mode,
            "session": session,
            "task": task,
        }
    if name == "tsa.knowledge.search":
        _, state = project_state(project_root)
        query = arguments.get("query")
        if not isinstance(query, str) or not query.strip():
            raise MCPError(-32602, "query is required")
        limit = arguments.get("limit", 10)
        if not isinstance(limit, int) or limit < 1 or limit > 50:
            raise MCPError(-32602, "limit must be from 1 through 50")
        shared = bool(arguments.get("shared", False))
        if shared:
            records = load_shared_store()["records"]
        else:
            records = state["knowledge_records"]
        return {
            "ok": True,
            "count": len(search_records(records, query, limit)),
            "results": search_records(records, query, limit),
        }
    if name == "tsa.validate.plan":
        root, _ = project_state(project_root)
        changed = arguments.get("changed")
        if not isinstance(changed, list) or not all(isinstance(item, str) for item in changed):
            raise MCPError(-32602, "changed must be an array of file strings")
        criticality = arguments.get("criticality", "normal")
        if criticality not in {"low", "normal", "high", "critical"}:
            raise MCPError(-32602, "invalid validation criticality")
        return plan_validation(root, changed, criticality)
    if name == "tsa.handoff.inspect":
        handoff_file = arguments.get("handoff_file")
        if not isinstance(handoff_file, str):
            raise MCPError(-32602, "handoff_file is required")
        return inspect_handoff(project_root, handoff_file)
    raise MCPError(-32601, f"unknown tool: {name}")


def handle_request(request: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
        return response(request.get("id") if isinstance(request, dict) else None,
                        error={"code": -32600, "message": "Invalid Request"})
    method = request.get("method")
    id_value = request.get("id")
    params = request.get("params")
    if not isinstance(params, dict):
        params = {}
    try:
        if method == "initialize":
            result = {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "tsa-mcp", "version": __version__},
                "capabilities": {"tools": {}},
            }
        elif method == "tools/list":
            result = {"tools": tool_definitions()}
        elif method == "tools/call":
            name = params.get("name")
            arguments = params.get("arguments", {})
            if not isinstance(name, str):
                raise MCPError(-32602, "tool name is required")
            result = {"content": [{"type": "text", "text": json.dumps(call_tool(name, arguments), indent=2)}]}
        elif method == "ping":
            result = {"ok": True, "version": __version__}
        else:
            raise MCPError(-32601, f"method not found: {method}")
        return response(id_value, result=result)
    except MCPError as exc:
        data = exc.data if exc.data is not None else None
        error = {"code": exc.code, "message": exc.message}
        if data is not None:
            error["data"] = data
        return response(id_value, error=error)


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError as exc:
            sys.stdout.write(json.dumps(response(None, error={
                "code": -32700,
                "message": "Parse error",
                "data": {"line": exc.lineno},
            })) + "\n")
            sys.stdout.flush()
            continue
        sys.stdout.write(json.dumps(handle_request(request)) + "\n")
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
