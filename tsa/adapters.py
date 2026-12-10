from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from . import __version__


CORE_API_VERSION = "1.0"
ADAPTER_VERSION = "1.0"
SUPPORTED_SCHEMA_VERSION = 4


class AdapterError(Exception):
    pass


def discovery_payload(project: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "ok": True,
        "protocol_version": "1.0",
        "adapter": "tsa-core",
        "adapter_version": ADAPTER_VERSION,
        "core_api_version": CORE_API_VERSION,
        "cli_version": __version__,
        "storage_schema": SUPPORTED_SCHEMA_VERSION,
        "json_output": True,
        "project": project,
    }


def envelope(operation: str, project_id: str, revision: int, payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "protocol": "tsa-agent-adapter",
        "protocol_version": "1.0",
        "operation": operation,
        "project_id": project_id,
        "state_revision": revision,
        "payload": payload,
    }


def validate_handoff_payload(value: dict[str, Any], project_id: str) -> dict[str, Any]:
    required = (
        "project_id", "source_session_id", "task_id", "goal", "task_status",
        "accepted_decisions", "relevant_files", "validation_status",
        "validation_evidence", "outstanding_blockers", "suggested_next_action",
        "state_revision", "generation_timestamp",
    )
    missing = [name for name in required if name not in value]
    if missing:
        raise AdapterError("malformed handoff; missing: " + ", ".join(missing))
    if value["project_id"] != project_id:
        raise AdapterError("foreign-project handoff")
    return value


def mcp_tool_manifest() -> dict[str, Any]:
    tools = [
        "tsa.status",
        "tsa.context.prepare",
        "tsa.knowledge.search",
        "tsa.validate.plan",
        "tsa.handoff.inspect",
    ]
    return {
        "protocol": "MCP-compatible-tool-manifest",
        "version": "1.0",
        "tools": [{"name": name, "execution": "read-only stdio MCP server"} for name in tools],
        "security": {
            "arbitrary_shell": False,
            "project_root_containment": True,
            "shared_write_authorization": "explicit",
        },
    }
