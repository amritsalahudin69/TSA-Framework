from __future__ import annotations

import argparse
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from . import __version__
from .state import (
    SCHEMA_VERSION,
    TSAConflictError,
    TSAStateError,
    ProjectState,
    find_project_state,
    find_repository_root,
    load_project_state,
    mutate_project_state,
    state_path,
    write_project_state_atomic,
)


EXIT_OK = 0
EXIT_ERROR = 1
EXIT_STATE_ERROR = 2
EXIT_CONFLICT = 3
EXIT_HANDOFF_ERROR = 4

VALID_STATUSES = {"backlog", "todo", "in_progress", "blocked", "done", "cancelled"}
VALID_SESSION_STATUSES = {"open", "closed"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def canonical_path(path: Path) -> str:
    return str(path.resolve())


def emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(payload["message"])


def find_state(start: Path) -> tuple[Path, Path]:
    found = find_project_state(start)
    if found is None:
        raise TSAStateError("project not initialized")
    return found


def current_state(start: Path) -> tuple[Path, Path, ProjectState]:
    root, state_file = find_state(start)
    return root, state_file, load_project_state(state_file)


def session_by_id(state: ProjectState, session_id: str) -> dict[str, Any]:
    for session in state.sessions:
        if session["session_id"] == session_id:
            return session
    raise TSAStateError(f"session not found: {session_id}")


def task_by_id(state: ProjectState, task_id: str) -> dict[str, Any]:
    for task in state.tasks:
        if task["task_id"] == task_id:
            return task
    raise TSAStateError(f"task not found: {task_id}")


def brainstorm_by_id(state: ProjectState, brainstorm_id: str) -> dict[str, Any]:
    for record in state.brainstorms:
        if record["brainstorm_id"] == brainstorm_id:
            return record
    raise TSAStateError(f"brainstorm not found: {brainstorm_id}")


def decision_by_id(state: ProjectState, decision_id: str) -> dict[str, Any]:
    for record in state.decisions:
        if record["decision_id"] == decision_id:
            return record
    raise TSAStateError(f"decision not found: {decision_id}")


def plan_by_id(state: ProjectState, plan_id: str) -> dict[str, Any]:
    for record in state.plans:
        if record["plan_id"] == plan_id:
            return record
    raise TSAStateError(f"plan not found: {plan_id}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tsa", description="TSA Engineering Operating System CLI")
    parser.add_argument("--json", action="store_true", help="emit JSON where supported")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("version", help="print the TSA CLI version")
    sub.add_parser("doctor", help="check the local TSA CLI environment")
    sub.add_parser("init", help="initialize TSA state for this project")
    sub.add_parser("status", help="show this project's TSA state")

    session = sub.add_parser("session", help="manage project-local sessions")
    session_sub = session.add_subparsers(dest="session_command", required=True)
    create = session_sub.add_parser("create", help="create a session")
    create.add_argument("--id")
    create.add_argument("--title", default="Engineering session")
    create.add_argument("--json", action="store_true")
    list_parser = session_sub.add_parser("list", help="list sessions")
    list_parser.add_argument("--json", action="store_true")
    show = session_sub.add_parser("show", help="inspect a session")
    show.add_argument("session_id")
    show.add_argument("--json", action="store_true")
    resume = session_sub.add_parser("resume", help="resume a session")
    resume.add_argument("session_id")
    resume.add_argument("--json", action="store_true")
    close = session_sub.add_parser("close", help="close a session")
    close.add_argument("session_id")
    close.add_argument("--json", action="store_true")

    task = sub.add_parser("task", help="manage project tasks")
    task_sub = task.add_subparsers(dest="task_command", required=True)
    create = task_sub.add_parser("create", help="create a task")
    create.add_argument("--id")
    create.add_argument("--title", required=True)
    create.add_argument("--goal", required=True)
    create.add_argument("--session")
    create.add_argument("--criteria", action="append", default=[], help="repeatable acceptance criteria")
    create.add_argument("--json", action="store_true")
    show = task_sub.add_parser("show", help="inspect a task")
    show.add_argument("task_id")
    show.add_argument("--json", action="store_true")
    update = task_sub.add_parser("update", help="update a task")
    update.add_argument("task_id")
    update.add_argument("--revision", required=True, type=int)
    update.add_argument("--status", choices=sorted(VALID_STATUSES))
    update.add_argument("--title")
    update.add_argument("--goal")
    update.add_argument("--session")
    update.add_argument("--criteria", action="append")
    update.add_argument("--file", dest="files", action="append", default=[], help="changed file reference")
    update.add_argument("--decision", action="append", default=[], help="accepted decision")
    update.add_argument("--blocker", action="append", default=[], help="known blocker")
    update.add_argument("--validation", action="append", default=[], help="validation evidence")
    update.add_argument("--json", action="store_true")

    context = sub.add_parser("context", help="prepare bounded context")
    context_sub = context.add_subparsers(dest="context_command", required=True)
    prepare = context_sub.add_parser("prepare", help="prepare structured context")
    prepare.add_argument("--task")
    prepare.add_argument("--session")
    prepare.add_argument("--mode", type=int, choices=range(5), default=1)
    prepare.add_argument("--changed-file", action="append", default=[], help="repeatable changed file")
    prepare.add_argument("--brainstorm")
    prepare.add_argument("--decision")
    prepare.add_argument("--knowledge", action="append", default=[], help="accepted knowledge ID")
    prepare.add_argument("--json", action="store_true")

    handoff = sub.add_parser("handoff", help="create or inspect portable handoff snapshots")
    handoff_sub = handoff.add_subparsers(dest="handoff_command", required=True)
    create = handoff_sub.add_parser("create", help="create a handoff")
    create.add_argument("--task", required=True)
    create.add_argument("--session")
    create.add_argument("--output", required=True)
    create.add_argument("--brainstorm")
    create.add_argument("--decision")
    create.add_argument("--plan")
    create.add_argument("--knowledge", action="append", default=[], help="accepted knowledge reference")
    create.add_argument("--json", action="store_true")
    inspect_parser = handoff_sub.add_parser("inspect", help="inspect a handoff")
    inspect_parser.add_argument("handoff_file")
    inspect_parser.add_argument("--json", action="store_true")

    brainstorm = sub.add_parser("brainstorm", help="manage project-local brainstorms")
    brainstorm_sub = brainstorm.add_subparsers(dest="brainstorm_command", required=True)
    create = brainstorm_sub.add_parser("create", help="create a brainstorm")
    create.add_argument("--id")
    create.add_argument("--title", required=True)
    create.add_argument("--problem", required=True)
    create.add_argument("--goal", action="append", default=[], help="repeatable goal")
    create.add_argument("--constraint", action="append", default=[], help="repeatable constraint")
    create.add_argument("--fact", action="append", default=[], help="repeatable known fact")
    create.add_argument("--assumption", action="append", default=[], help="repeatable assumption")
    create.add_argument("--alternative", action="append", default=[], help="candidate solution")
    create.add_argument("--risk", action="append", default=[], help="known risk")
    create.add_argument("--json", action="store_true")
    show = brainstorm_sub.add_parser("show", help="inspect a brainstorm")
    show.add_argument("brainstorm_id")
    show.add_argument("--json", action="store_true")
    list_parser = brainstorm_sub.add_parser("list", help="list brainstorms")
    list_parser.add_argument("--json", action="store_true")
    evaluate = brainstorm_sub.add_parser("evaluate", help="evaluate or revise a brainstorm")
    evaluate.add_argument("brainstorm_id")
    evaluate.add_argument("--revision", required=True, type=int)
    evaluate.add_argument("--status", choices=["DRAFT", "EVALUATED", "APPROVED", "HANDOFF_READY", "REJECTED"], required=True)
    evaluate.add_argument("--feasibility")
    evaluate.add_argument("--tradeoff", action="append", default=[], help="repeatable tradeoff")
    evaluate.add_argument("--risk", action="append", default=[], help="repeatable risk")
    evaluate.add_argument("--alternative", action="append", default=[], help="candidate solution")
    evaluate.add_argument("--selected")
    evaluate.add_argument("--json", action="store_true")
    decide = brainstorm_sub.add_parser("decide", help="create an approved project-local decision")
    decide.add_argument("brainstorm_id")
    decide.add_argument("--revision", required=True, type=int)
    decide.add_argument("--owner", required=True)
    decide.add_argument("--reason", required=True)
    decide.add_argument("--evidence", action="append", default=[], help="supporting evidence")
    decide.add_argument("--alternative", action="append", default=[], help="considered alternative")
    decide.add_argument("--output", action="append", default=[], help="expected production output")
    decide.add_argument("--authorized", action="store_true", help="explicit approval authorization")
    decide.add_argument("--json", action="store_true")

    project = sub.add_parser("project", help="plan or scaffold project pre-production")
    project_sub = project.add_subparsers(dest="project_command", required=True)
    plan = project_sub.add_parser("plan", help="create an adaptive foundation plan")
    plan.add_argument("--decision", required=True)
    plan.add_argument("--revision", required=True, type=int)
    plan.add_argument("--requirement", action="append", default=[], help="repeatable requirement")
    plan.add_argument("--assumption", action="append", default=[], help="repeatable assumption")
    plan.add_argument("--blocker", action="append", default=[], help="repeatable blocker")
    plan.add_argument("--artifact", action="append", default=[], help="artifact key")
    plan.add_argument("--relational", action="store_true", help="approved relational data model")
    plan.add_argument("--entity", action="append", default=[], help="relational entity")
    plan.add_argument("--relationship", action="append", default=[], help="relational relationship")
    plan.add_argument("--knowledge", action="append", default=[], help="accepted knowledge reference")
    plan.add_argument("--json", action="store_true")
    scaffold = project_sub.add_parser("scaffold", help="dry-run or generate an approved foundation")
    scaffold.add_argument("--plan", required=True)
    scaffold.add_argument("--dry-run", action="store_true")
    scaffold.add_argument("--force-existing", action="store_true", help="explicitly authorize existing-file conflicts")
    scaffold.add_argument("--json", action="store_true")
    inspect_parser = project_sub.add_parser("inspect", help="inspect P2 project foundation state")
    inspect_parser.add_argument("--json", action="store_true")

    knowledge = sub.add_parser("knowledge", help="manage governed engineering knowledge")
    knowledge_sub = knowledge.add_subparsers(dest="knowledge_command", required=True)
    import_parser = knowledge_sub.add_parser("import", help="import project-local knowledge metadata")
    import_parser.add_argument("--id", required=True)
    import_parser.add_argument("--title", required=True)
    import_parser.add_argument("--category", required=True)
    import_parser.add_argument("--source", required=True)
    import_parser.add_argument("--source-version")
    import_parser.add_argument("--document")
    import_parser.add_argument("--classification", choices=["FACT", "INFERENCE", "HYPOTHESIS", "PRACTICE"], default="INFERENCE")
    import_parser.add_argument("--applicability", action="append", default=[], help="repeatable applicability")
    import_parser.add_argument("--exclusion", action="append", default=[], help="repeatable exclusion")
    import_parser.add_argument("--dependency", action="append", default=[], help="repeatable dependency")
    import_parser.add_argument("--assumption", action="append", default=[], help="repeatable assumption")
    import_parser.add_argument("--evidence", action="append", default=[], help="repeatable verification evidence")
    import_parser.add_argument("--limitation", action="append", default=[], help="repeatable limitation")
    import_parser.add_argument("--scope", choices=["PROJECT", "SHARED"], default="PROJECT")
    import_parser.add_argument("--authorized", action="store_true")
    import_parser.add_argument("--json", action="store_true")
    for name in ("list", "show", "verify", "promote", "supersede", "retire"):
        parser_obj = knowledge_sub.add_parser(name)
        parser_obj.add_argument("--json", action="store_true")
    knowledge_sub.choices["list"].add_argument("--shared", action="store_true")
    knowledge_sub.choices["show"].add_argument("knowledge_id")
    knowledge_sub.choices["show"].add_argument("--shared", action="store_true")
    knowledge_sub.choices["verify"].add_argument("knowledge_id")
    knowledge_sub.choices["verify"].add_argument("--revision", required=True, type=int)
    knowledge_sub.choices["verify"].add_argument("--evidence", action="append", default=[], required=True)
    knowledge_sub.choices["verify"].add_argument("--status", choices=["VERIFIED", "TRIAL", "ACCEPTED"], default="VERIFIED")
    knowledge_sub.choices["verify"].add_argument("--shared", action="store_true")
    knowledge_sub.choices["promote"].add_argument("knowledge_id")
    knowledge_sub.choices["promote"].add_argument("--revision", required=True, type=int)
    knowledge_sub.choices["promote"].add_argument("--authorized", action="store_true")
    knowledge_sub.choices["promote"].add_argument("--scope", choices=["SHARED"], default="SHARED")
    knowledge_sub.choices["supersede"].add_argument("knowledge_id")
    knowledge_sub.choices["supersede"].add_argument("--revision", required=True, type=int)
    knowledge_sub.choices["supersede"].add_argument("--by", dest="superseded_by", required=True)
    knowledge_sub.choices["retire"].add_argument("knowledge_id")
    knowledge_sub.choices["retire"].add_argument("--revision", required=True, type=int)
    search = knowledge_sub.add_parser("search")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=10)
    search.add_argument("--shared", action="store_true")
    search.add_argument("--json", action="store_true")
    reuse = knowledge_sub.add_parser("reuse")
    reuse.add_argument("knowledge_id")
    reuse.add_argument("--shared", action="store_true")
    reuse.add_argument("--evidence", action="append", default=[], help="receiving-project reuse evidence")
    reuse.add_argument("--json", action="store_true")

    impact = sub.add_parser("impact", help="analyze change impact")
    impact_sub = impact.add_subparsers(dest="impact_command", required=True)
    analyze = impact_sub.add_parser("analyze")
    analyze.add_argument("--changed", action="append", default=[], required=True)
    analyze.add_argument("--criticality", choices=["low", "normal", "high", "critical"], default="normal")
    analyze.add_argument("--json", action="store_true")

    validate = sub.add_parser("validate", help="plan or run targeted validation")
    validate_sub = validate.add_subparsers(dest="validate_command", required=True)
    plan = validate_sub.add_parser("plan")
    plan.add_argument("--changed", action="append", default=[], required=True)
    plan.add_argument("--criticality", choices=["low", "normal", "high", "critical"], default="normal")
    plan.add_argument("--json", action="store_true")
    run = validate_sub.add_parser("run")
    run.add_argument("--changed", action="append", default=[], help="repeatable changed file")
    run.add_argument("--command", dest="trusted_commands", action="append", required=True, help="trusted command and arguments")
    run.add_argument("--json", action="store_true")

    # P0-compatible JSON after subcommands may be supplied by the subparsers above.
    for command in ("version", "doctor", "init", "status"):
        sub.choices[command].add_argument("--json", action="store_true", default=argparse.SUPPRESS)

    agent = sub.add_parser("agent", help="discover and prepare standards-compatible agent integration")
    agent_sub = agent.add_subparsers(dest="agent_command", required=True)
    agent_discover = agent_sub.add_parser("discover")
    agent_discover.add_argument("--json", action="store_true")
    agent_context = agent_sub.add_parser("context")
    agent_context.add_argument("--task")
    agent_context.add_argument("--session")
    agent_context.add_argument("--mode", type=int, choices=range(5), default=3)
    agent_context.add_argument("--knowledge", action="append", default=[], help="accepted knowledge reference")
    agent_context.add_argument("--json", action="store_true")
    agent_handoff = agent_sub.add_parser("handoff")
    agent_handoff.add_argument("--task", required=True)
    agent_handoff.add_argument("--session")
    agent_handoff.add_argument("--output", required=True)
    agent_handoff.add_argument("--json", action="store_true")

    mcp = sub.add_parser("mcp", help="inspect standards-compatible MCP tool manifest")
    mcp_sub = mcp.add_subparsers(dest="mcp_command", required=True)
    mcp_manifest = mcp_sub.add_parser("manifest")
    mcp_manifest.add_argument("--json", action="store_true")

    release = sub.add_parser("release", help="inspect staged package compatibility")
    release_sub = release.add_subparsers(dest="release_command", required=True)
    release_matrix = release_sub.add_parser("matrix")
    release_matrix.add_argument("--json", action="store_true")
    release_integrity = release_sub.add_parser("integrity")
    release_integrity.add_argument("--root", default=".")
    release_integrity.add_argument("--json", action="store_true")
    return parser


def command_version(as_json: bool) -> int:
    payload = {"ok": True, "version": __version__, "message": f"tsa {__version__}"}
    emit(payload, as_json)
    return EXIT_OK


def command_init(start: Path, as_json: bool) -> int:
    root = find_repository_root(start)
    existing = find_project_state(start)
    if existing is not None:
        existing_root, state_file = existing
        try:
            state = load_project_state(state_file)
        except TSAStateError as exc:
            payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
            emit(payload, as_json)
            return EXIT_STATE_ERROR
        payload = {
            "ok": True,
            "initialized": False,
            "project_id": state.project_id,
            "repository_path": state.repository_path,
            "schema_version": state.schema_version,
            "revision": state.revision,
            "message": f"Project already initialized: {existing_root}",
        }
        emit(payload, as_json)
        return EXIT_OK

    state = ProjectState(
        schema_version=SCHEMA_VERSION,
        project_id=str(uuid.uuid4()),
        repository_path=canonical_path(root),
        created_at=utc_now(),
        current_session_id=None,
        revision=1,
        sessions=[],
        tasks=[],
        brainstorms=[],
        decisions=[],
        plans=[],
        generation_outcomes=[],
        knowledge_records=[],
        knowledge_reuses=[],
    )
    target = state_path(root)
    try:
        write_project_state_atomic(target, state)
    except OSError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_ERROR
    payload = {
        "ok": True,
        "initialized": True,
        "project_id": state.project_id,
        "repository_path": state.repository_path,
        "schema_version": SCHEMA_VERSION,
        "revision": state.revision,
        "message": f"Initialized TSA project: {root}",
    }
    emit(payload, as_json)
    return EXIT_OK


def command_status(start: Path, as_json: bool) -> int:
    try:
        root, state_file, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_STATE_ERROR
    payload = {
        "ok": True,
        "project_id": state.project_id,
        "repository_path": state.repository_path,
        "schema_version": state.schema_version,
        "revision": state.revision,
        "state_file": canonical_path(state_file),
        "current_session_id": state.current_session_id,
        "session_count": len(state.sessions),
        "task_count": len(state.tasks),
        "brainstorm_count": len(state.brainstorms),
        "decision_count": len(state.decisions),
        "plan_count": len(state.plans),
        "message": f"TSA project: {root}",
    }
    emit(payload, as_json)
    return EXIT_OK


def command_doctor(start: Path, as_json: bool) -> int:
    checks: list[dict[str, Any]] = []
    python_ok = sys.version_info >= (3, 10)
    checks.append({"name": "python", "ok": python_ok, "detail": f"Python {sys.version_info.major}.{sys.version_info.minor}"})
    found = find_project_state(start)
    state_ok = False
    state_detail = "No TSA project initialized"
    if found is not None:
        _, state_file = found
        try:
            state = load_project_state(state_file)
            state_ok = True
            state_detail = f"Valid schema {state.schema_version}, revision {state.revision}"
        except TSAStateError as exc:
            state_detail = str(exc)
    checks.append({"name": "project-state", "ok": state_ok, "detail": state_detail})
    git_ok = (find_repository_root(start) / ".git").exists()
    checks.append({"name": "git-worktree", "ok": git_ok, "detail": "Git root detected" if git_ok else "No Git root; directory fallback"})
    package_ok = True
    try:
        from tsa import __version__
        package_ok = bool(__version__)
    except Exception as exc:
        package_ok = False
    checks.append({"name": "package", "ok": package_ok, "detail": "tsa package importable"})
    ok = python_ok and package_ok and (not found or state_ok)
    payload = {"ok": ok, "checks": checks, "message": "TSA doctor: PASS" if ok else "TSA doctor: FAIL"}
    emit(payload, as_json)
    return EXIT_OK if ok else EXIT_STATE_ERROR


def command_session_create(start: Path, args: argparse.Namespace) -> int:
    try:
        _, state_file, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, getattr(args, "json", False))
        return EXIT_STATE_ERROR
    session_id = args.id or str(uuid.uuid4())
    if any(item["session_id"] == session_id for item in state.sessions):
        payload = {"ok": False, "error": f"session already exists: {session_id}", "message": "ERROR: session already exists"}
        emit(payload, args.json)
        return EXIT_CONFLICT

    def mutate(current: ProjectState) -> ProjectState:
        sessions = list(current.sessions)
        sessions.append({
            "session_id": session_id,
            "title": args.title,
            "status": "open",
            "created_at": utc_now(),
            "updated_at": utc_now(),
            "closed_at": None,
            "task_ids": [],
        })
        current.current_session_id = session_id
        current.sessions = sessions
        return current

    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except TSAConflictError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    payload = {"ok": True, "session_id": session_id, "revision": updated.revision, "message": f"Created session: {session_id}"}
    emit(payload, args.json)
    return EXIT_OK


def command_session_list(start: Path, as_json: bool) -> int:
    try:
        _, _, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_STATE_ERROR
    payload = {"ok": True, "sessions": state.sessions, "count": len(state.sessions), "message": f"{len(state.sessions)} session(s)"}
    emit(payload, as_json)
    return EXIT_OK


def command_session_show(start: Path, session_id: str, as_json: bool) -> int:
    try:
        _, _, state = current_state(start)
        session = session_by_id(state, session_id)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_STATE_ERROR
    payload = {"ok": True, "session": session, "message": f"Session: {session_id}"}
    emit(payload, as_json)
    return EXIT_OK


def command_session_resume(start: Path, session_id: str, as_json: bool) -> int:
    try:
        _, state_file, state = current_state(start)
        session_by_id(state, session_id)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_STATE_ERROR

    def mutate(current: ProjectState) -> ProjectState:
        for session in current.sessions:
            if session["session_id"] == session_id:
                session["status"] = "open"
                session["closed_at"] = None
                session["updated_at"] = utc_now()
        current.current_session_id = session_id
        return current

    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except (TSAConflictError, TSAStateError) as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_CONFLICT
    payload = {"ok": True, "session_id": session_id, "revision": updated.revision, "message": f"Resumed session: {session_id}"}
    emit(payload, as_json)
    return EXIT_OK


def command_session_close(start: Path, session_id: str, as_json: bool) -> int:
    try:
        _, state_file, state = current_state(start)
        session_by_id(state, session_id)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_STATE_ERROR

    def mutate(current: ProjectState) -> ProjectState:
        for session in current.sessions:
            if session["session_id"] == session_id:
                session["status"] = "closed"
                session["closed_at"] = utc_now()
                session["updated_at"] = utc_now()
        if current.current_session_id == session_id:
            current.current_session_id = None
        return current

    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except (TSAConflictError, TSAStateError) as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_CONFLICT
    payload = {"ok": True, "session_id": session_id, "revision": updated.revision, "message": f"Closed session: {session_id}"}
    emit(payload, as_json)
    return EXIT_OK


def command_task_create(start: Path, args: argparse.Namespace) -> int:
    try:
        _, state_file, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    task_id = args.id or str(uuid.uuid4())
    if any(item["task_id"] == task_id for item in state.tasks):
        payload = {"ok": False, "error": f"task already exists: {task_id}", "message": "ERROR: task already exists"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    if args.session:
        try:
            session_by_id(state, args.session)
        except TSAStateError as exc:
            payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
            emit(payload, args.json)
            return EXIT_STATE_ERROR

    def mutate(current: ProjectState) -> ProjectState:
        timestamp = utc_now()
        current.tasks.append({
            "task_id": task_id,
            "project_id": current.project_id,
            "title": args.title,
            "goal": args.goal,
            "status": "todo",
            "responsible_session_id": args.session,
            "acceptance_criteria": list(args.criteria),
            "changed_files": [],
            "validation_evidence": [],
            "decisions": [],
            "blockers": [],
            "created_at": timestamp,
            "updated_at": timestamp,
            "revision": 1,
            "history": [{"revision": 1, "status": "todo", "timestamp": timestamp, "summary": "Task created"}],
        })
        if args.session:
            for session in current.sessions:
                if session["session_id"] == args.session:
                    session["task_ids"] = list(set(session["task_ids"] + [task_id]))
                    session["updated_at"] = timestamp
        return current

    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except TSAConflictError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    payload = {"ok": True, "task_id": task_id, "revision": updated.revision, "message": f"Created task: {task_id}"}
    emit(payload, args.json)
    return EXIT_OK


def command_task_show(start: Path, task_id: str, as_json: bool) -> int:
    try:
        _, _, state = current_state(start)
        task = task_by_id(state, task_id)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_STATE_ERROR
    payload = {"ok": True, "task": task, "message": f"Task: {task_id}"}
    emit(payload, as_json)
    return EXIT_OK


def command_task_update(start: Path, args: argparse.Namespace) -> int:
    try:
        _, state_file, state = current_state(start)
        task = task_by_id(state, args.task_id)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR

    if task["revision"] != args.revision:
        payload = {
            "ok": False,
            "error": f"task revision conflict: expected {args.revision}, current {task['revision']}",
            "message": "ERROR: stale task revision",
        }
        emit(payload, args.json)
        return EXIT_CONFLICT

    def mutate(current: ProjectState) -> ProjectState:
        target = task_by_id(current, args.task_id)
        if target["revision"] != args.revision:
            raise TSAConflictError(
                f"task revision conflict: expected {args.revision}, current {target['revision']}"
            )
        old_status = target["status"]
        if args.status:
            allowed = {
                "backlog": {"todo", "cancelled"},
                "todo": {"in_progress", "blocked", "cancelled", "done"},
                "in_progress": {"blocked", "todo", "done", "cancelled"},
                "blocked": {"todo", "in_progress", "cancelled", "done"},
                "done": set(),
                "cancelled": set(),
            }
            if args.status != old_status and args.status not in allowed.get(old_status, set()):
                raise TSAStateError(
                    f"invalid task status transition: {old_status} -> {args.status}"
                )
            target["status"] = args.status
        if args.title is not None:
            target["title"] = args.title
        if args.goal is not None:
            target["goal"] = args.goal
        if args.session is not None:
            session_by_id(current, args.session)
            target["responsible_session_id"] = args.session
        if args.criteria is not None:
            target["acceptance_criteria"] = list(args.criteria)
        for field_name, values in (
            ("changed_files", args.files),
            ("decisions", args.decision),
            ("blockers", args.blocker),
            ("validation_evidence", args.validation),
        ):
            if values:
                target[field_name] = list(dict.fromkeys(target[field_name] + values))
        target["revision"] += 1
        target["updated_at"] = utc_now()
        target["history"].append({
            "revision": target["revision"],
            "status": target["status"],
            "timestamp": target["updated_at"],
            "summary": "Task updated",
        })
        return current

    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except TSAConflictError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    payload = {
        "ok": True,
        "task_id": args.task_id,
        "task_revision": task_by_id(updated, args.task_id)["revision"],
        "state_revision": updated.revision,
        "message": f"Updated task: {args.task_id}",
    }
    emit(payload, args.json)
    return EXIT_OK


def command_context_prepare(start: Path, args: argparse.Namespace) -> int:
    try:
        root, _, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR

    missing: list[str] = []
    selected_task = None
    if args.task:
        try:
            selected_task = task_by_id(state, args.task)
        except TSAStateError as exc:
            missing.append(str(exc))

    selected_session = None
    if args.session:
        try:
            selected_session = session_by_id(state, args.session)
        except TSAStateError as exc:
            missing.append(str(exc))

    selected_brainstorm = None
    if getattr(args, "brainstorm", None):
        try:
            selected_brainstorm = brainstorm_by_id(state, args.brainstorm)
        except TSAStateError as exc:
            missing.append(str(exc))

    selected_decision = None
    if getattr(args, "decision", None):
        try:
            selected_decision = decision_by_id(state, args.decision)
        except TSAStateError as exc:
            missing.append(str(exc))

    selected_knowledge = []
    for knowledge_id in getattr(args, "knowledge", []):
        try:
            record = next(
                item for item in state.knowledge_records
                if item["knowledge_id"] == knowledge_id
            )
            if record["lifecycle_status"] not in {"VERIFIED", "TRIAL", "ACCEPTED", "PROMOTED"}:
                missing.append(f"knowledge not reusable: {knowledge_id}")
            else:
                selected_knowledge.append({
                    "knowledge_id": knowledge_id,
                    "status": record["lifecycle_status"],
                    "source": record["source"],
                    "revision": record["revision"],
                })
        except StopIteration:
            missing.append(f"knowledge not found: {knowledge_id}")

    mode_prompt_names = {
        0: "MODE_0_DIRECT.md",
        1: "MODE_1_MICRO_PATCH.md",
        2: "MODE_2_FEATURE_PATCH.md",
        3: "MODE_3_FOUNDATION.md",
        4: "MODE_4_REVIEW.md",
    }
    relevant_sources = [
        "README_FIRST.md",
        "README for agent.md",
        f"prompt/{mode_prompt_names[args.mode]}",
    ]
    if args.mode == 3:
        relevant_sources.extend(["SOURCE_CAPABILITY_MAP.md", "docs/ARCHITECTURE.md", "docs/DECISION_LOG.md"])
    elif args.mode == 4:
        relevant_sources.extend(["docs/CURRENT_STATE.md", "SOURCE_CAPABILITY_MAP.md"])
    changed_files = list(args.changed_file)
    if selected_task:
        changed_files = list(dict.fromkeys(changed_files + selected_task["changed_files"]))

    known_decisions = selected_task["decisions"] if selected_task else []
    blockers = selected_task["blockers"] if selected_task else []
    evidence = selected_task["validation_evidence"] if selected_task else []

    context_payload = {
        "ok": not missing,
        "project_id": state.project_id,
        "project_root": canonical_path(root),
        "state_revision": state.revision,
        "runtime_mode": args.mode,
        "session": selected_session,
        "task": selected_task,
        "brainstorm": selected_brainstorm,
        "engineering_decision": selected_decision,
        "knowledge_references": selected_knowledge,
        "relevant_sources": relevant_sources,
        "changed_files": changed_files,
        "direct_dependencies": [],
        "accepted_decisions": known_decisions,
        "validation_evidence": evidence,
        "known_blockers": blockers,
        "missing_or_stale": missing,
        "message": "Context prepared" if not missing else "Context prepared with missing or stale references",
    }
    emit(context_payload, args.json)
    return EXIT_OK if not missing else EXIT_STATE_ERROR


def write_json_atomic(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    import tempfile
    import os
    fd, temp_name = tempfile.mkstemp(prefix="handoff.", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(value, handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def command_handoff_create(start: Path, args: argparse.Namespace) -> int:
    try:
        _, _, state = current_state(start)
        task = task_by_id(state, args.task)
        session = session_by_id(state, args.session) if args.session else None
        brainstorm = brainstorm_by_id(state, args.brainstorm) if getattr(args, "brainstorm", None) else None
        decision = decision_by_id(state, args.decision) if getattr(args, "decision", None) else None
        plan = plan_by_id(state, args.plan) if getattr(args, "plan", None) else None
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR

    handoff = {
        "handoff_schema": 1,
        "project_id": state.project_id,
        "source_session_id": session["session_id"] if session else task["responsible_session_id"],
        "task_id": task["task_id"],
        "goal": task["goal"],
        "task_status": task["status"],
        "task_revision": task["revision"],
        "accepted_decisions": task["decisions"],
        "relevant_files": task["changed_files"],
        "validation_status": "passing" if task["validation_evidence"] else "unknown",
        "validation_evidence": task["validation_evidence"],
        "outstanding_blockers": task["blockers"],
        "suggested_next_action": (
            task["blockers"][0] if task["blockers"] else "Continue the first incomplete acceptance criterion"
        ),
        "state_revision": state.revision,
        "generation_timestamp": utc_now(),
        "brainstorm_id": brainstorm["brainstorm_id"] if brainstorm else None,
        "brainstorm_status": brainstorm["status"] if brainstorm else None,
        "decision_id": decision["decision_id"] if decision else None,
        "decision_revision": decision["revision"] if decision else None,
        "plan_id": plan["plan_id"] if plan else None,
        "artifact_references": plan["artifact_ids"] if plan else [],
        "knowledge_references": list(getattr(args, "knowledge", [])),
    }
    try:
        write_json_atomic(Path(args.output).resolve(), handoff)
    except OSError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_ERROR
    payload = {"ok": True, "handoff_file": canonical_path(Path(args.output)), "project_id": state.project_id, "state_revision": state.revision, "message": f"Created handoff: {args.output}"}
    emit(payload, args.json)
    return EXIT_OK


def command_handoff_inspect(start: Path, handoff_file: str, as_json: bool) -> int:
    try:
        _, _, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_STATE_ERROR
    try:
        handoff = json.loads(Path(handoff_file).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        payload = {"ok": False, "error": f"malformed handoff JSON: {exc}", "message": "ERROR: malformed handoff"}
        emit(payload, as_json)
        return EXIT_HANDOFF_ERROR
    except OSError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_HANDOFF_ERROR
    foreign = handoff.get("project_id") != state.project_id
    stale = handoff.get("state_revision", -1) < state.revision
    required = (
        "handoff_schema", "project_id", "source_session_id", "task_id", "goal",
        "task_status", "accepted_decisions", "relevant_files", "validation_status",
        "validation_evidence", "outstanding_blockers", "suggested_next_action",
        "state_revision", "generation_timestamp",
    )
    missing = [key for key in required if key not in handoff]
    if missing:
        payload = {"ok": False, "error": "malformed handoff; missing: " + ", ".join(missing), "message": "ERROR: malformed handoff"}
        emit(payload, as_json)
        return EXIT_HANDOFF_ERROR
    if foreign:
        payload = {"ok": False, "foreign_project": True, "stale": stale, "error": "handoff belongs to another project", "message": "ERROR: foreign-project handoff rejected"}
        emit(payload, as_json)
        return EXIT_HANDOFF_ERROR
    payload = {"ok": True, "handoff": handoff, "foreign_project": False, "stale": stale, "message": "Handoff valid" if not stale else "Handoff valid but stale"}
    emit(payload, as_json)
    return EXIT_OK


def command_brainstorm_create(start: Path, args: argparse.Namespace) -> int:
    try:
        _, state_file, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    brainstorm_id = args.id or str(uuid.uuid4())
    if any(item["brainstorm_id"] == brainstorm_id for item in state.brainstorms):
        payload = {"ok": False, "error": f"brainstorm already exists: {brainstorm_id}", "message": "ERROR: brainstorm already exists"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    timestamp = utc_now()
    record = {
        "brainstorm_id": brainstorm_id,
        "project_id": state.project_id,
        "title": args.title,
        "problem": args.problem,
        "goals": list(args.goal),
        "constraints": list(args.constraint),
        "known_facts": list(args.fact),
        "assumptions": list(args.assumption),
        "candidates": list(args.alternative),
        "risks": list(args.risk),
        "tradeoffs": [],
        "feasibility": None,
        "status": "DRAFT",
        "selected_solution": None,
        "decision_id": None,
        "revision": 1,
        "created_at": timestamp,
        "updated_at": timestamp,
        "history": [{"revision": 1, "status": "DRAFT", "timestamp": timestamp, "summary": "Brainstorm created"}],
    }

    def mutate(current: ProjectState) -> ProjectState:
        current.brainstorms.append(record)
        return current

    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except TSAConflictError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    payload = {"ok": True, "brainstorm_id": brainstorm_id, "revision": updated.revision, "message": f"Created brainstorm: {brainstorm_id}"}
    emit(payload, args.json)
    return EXIT_OK


def command_brainstorm_list(start: Path, as_json: bool) -> int:
    try:
        _, _, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_STATE_ERROR
    payload = {"ok": True, "brainstorms": state.brainstorms, "count": len(state.brainstorms), "message": f"{len(state.brainstorms)} brainstorm(s)"}
    emit(payload, as_json)
    return EXIT_OK


def command_brainstorm_show(start: Path, brainstorm_id: str, as_json: bool) -> int:
    try:
        _, _, state = current_state(start)
        record = brainstorm_by_id(state, brainstorm_id)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_STATE_ERROR
    payload = {"ok": True, "brainstorm": record, "message": f"Brainstorm: {brainstorm_id}"}
    emit(payload, as_json)
    return EXIT_OK


def command_brainstorm_evaluate(start: Path, args: argparse.Namespace) -> int:
    try:
        _, state_file, state = current_state(start)
        record = brainstorm_by_id(state, args.brainstorm_id)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if record["revision"] != args.revision:
        payload = {"ok": False, "error": f"brainstorm revision conflict: expected {args.revision}, current {record['revision']}", "message": "ERROR: stale brainstorm revision"}
        emit(payload, args.json)
        return EXIT_CONFLICT

    def mutate(current: ProjectState) -> ProjectState:
        target = brainstorm_by_id(current, args.brainstorm_id)
        if target["revision"] != args.revision:
            raise TSAConflictError("stale brainstorm revision")
        old = target["status"]
        allowed = {
            "DRAFT": {"EVALUATED", "REJECTED"},
            "EVALUATED": {"APPROVED", "HANDOFF_READY", "REJECTED", "DRAFT"},
            "APPROVED": {"HANDOFF_READY", "REJECTED", "EVALUATED"},
            "HANDOFF_READY": {"EVALUATED", "REJECTED"},
            "REJECTED": {"DRAFT", "EVALUATED"},
        }
        if args.status != old and args.status not in allowed.get(old, set()):
            raise TSAStateError(f"invalid brainstorm status transition: {old} -> {args.status}")
        target["status"] = args.status
        if args.feasibility is not None:
            target["feasibility"] = args.feasibility
        for field, values in (("tradeoffs", args.tradeoff), ("risks", args.risk), ("candidates", args.alternative)):
            if values:
                target[field] = list(dict.fromkeys(target[field] + values))
        if args.selected is not None:
            if args.selected not in target["candidates"]:
                raise TSAStateError("selected solution must be one of the candidate solutions")
            target["selected_solution"] = args.selected
        target["revision"] += 1
        target["updated_at"] = utc_now()
        target["history"].append({
            "revision": target["revision"],
            "status": target["status"],
            "timestamp": target["updated_at"],
            "summary": "Brainstorm evaluated",
        })
        return current

    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except TSAConflictError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    payload = {"ok": True, "brainstorm_id": args.brainstorm_id, "state_revision": updated.revision, "message": "Brainstorm evaluated"}
    emit(payload, args.json)
    return EXIT_OK


def command_brainstorm_decide(start: Path, args: argparse.Namespace) -> int:
    try:
        _, state_file, state = current_state(start)
        record = brainstorm_by_id(state, args.brainstorm_id)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if record["revision"] != args.revision:
        payload = {"ok": False, "error": "stale brainstorm revision", "message": "ERROR: stale brainstorm revision"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    if record["status"] not in {"APPROVED", "HANDOFF_READY"}:
        payload = {"ok": False, "error": "brainstorm must be APPROVED or HANDOFF_READY before decision", "message": "ERROR: unsupported decision state"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if not args.authorized:
        payload = {"ok": False, "error": "decision approval requires explicit --authorized", "message": "ERROR: decision not authorized"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    decision_id = str(uuid.uuid4())
    timestamp = utc_now()
    decision = {
        "decision_id": decision_id,
        "project_id": state.project_id,
        "brainstorm_id": args.brainstorm_id,
        "owner": args.owner,
        "reason": args.reason,
        "supporting_evidence": list(args.evidence),
        "alternatives_considered": list(args.alternative),
        "approval_state": "APPROVED",
        "authorized": True,
        "expected_outputs": list(args.output),
        "revision": 1,
        "created_at": timestamp,
        "updated_at": timestamp,
        "history": [{"revision": 1, "approval_state": "APPROVED", "timestamp": timestamp, "summary": "Decision authorized"}],
    }

    def mutate(current: ProjectState) -> ProjectState:
        target = brainstorm_by_id(current, args.brainstorm_id)
        if target["revision"] != args.revision:
            raise TSAConflictError("stale brainstorm revision")
        target["decision_id"] = decision_id
        target["selected_solution"] = target["selected_solution"] or "Approved via decision"
        target["revision"] += 1
        target["updated_at"] = timestamp
        target["history"].append({"revision": target["revision"], "status": target["status"], "timestamp": timestamp, "summary": "Decision accepted"})
        current.decisions.append(decision)
        return current

    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except TSAConflictError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    payload = {"ok": True, "decision_id": decision_id, "brainstorm_id": args.brainstorm_id, "state_revision": updated.revision, "message": "Decision approved"}
    emit(payload, args.json)
    return EXIT_OK


def command_project_plan(start: Path, args: argparse.Namespace) -> int:
    try:
        _, state_file, state = current_state(start)
        decision = decision_by_id(state, args.decision)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if decision["revision"] != args.revision:
        payload = {"ok": False, "error": "stale decision revision", "message": "ERROR: stale decision revision"}
        emit(payload, args.json)
        return EXIT_CONFLICT

    artifact_ids = list(dict.fromkeys(args.artifact))
    if not artifact_ids:
        artifact_ids = ["brief", "architecture", "blueprint", "roadmap", "acceptance", "dependencies", "plan"]
    if args.relational:
        if not args.entity or not args.relationship:
            payload = {"ok": False, "error": "relational planning requires approved entities and relationships", "message": "ERROR: incomplete relational requirements"}
            emit(payload, args.json)
            return EXIT_STATE_ERROR
        if "erd" not in artifact_ids:
            artifact_ids.append("erd")
    elif "erd" in artifact_ids:
        artifact_ids.remove("erd")

    from .preproduction import ARTIFACT_NAMES
    unknown = [item for item in artifact_ids if item not in ARTIFACT_NAMES]
    if unknown:
        payload = {"ok": False, "error": "unknown artifact key(s): " + ", ".join(unknown), "message": "ERROR: unknown artifact"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR

    timestamp = utc_now()
    plan_id = str(uuid.uuid4())
    plan = {
        "plan_id": plan_id,
        "project_id": state.project_id,
        "decision_id": decision["decision_id"],
        "brainstorm_id": decision["brainstorm_id"],
        "requirements": list(args.requirement),
        "assumptions": list(args.assumption),
        "blockers": list(args.blocker),
        "artifact_ids": artifact_ids,
        "relational": bool(args.relational),
        "entities": list(args.entity),
        "relationships": list(args.relationship),
        "knowledge_references": list(args.knowledge),
        "revision": 1,
        "created_at": timestamp,
        "updated_at": timestamp,
        "history": [{"revision": 1, "timestamp": timestamp, "summary": "Foundation plan created"}],
    }

    def mutate(current: ProjectState) -> ProjectState:
        target = decision_by_id(current, args.decision)
        if target["revision"] != args.revision:
            raise TSAConflictError("stale decision revision")
        current.plans.append(plan)
        return current

    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except TSAConflictError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    payload = {"ok": True, "plan_id": plan_id, "decision_id": decision["decision_id"], "artifact_ids": artifact_ids, "state_revision": updated.revision, "message": "Foundation plan created"}
    emit(payload, args.json)
    return EXIT_OK


def command_project_scaffold(start: Path, args: argparse.Namespace) -> int:
    try:
        root, state_file, state = current_state(start)
        plan = plan_by_id(state, args.plan)
        decision = decision_by_id(state, plan["decision_id"])
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if decision["approval_state"] != "APPROVED" or not decision["authorized"]:
        payload = {"ok": False, "error": "foundation requires an approved authorized decision", "message": "ERROR: decision not approved"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR

    from .preproduction import artifact_content, preview_files, safe_project_target

    preview = preview_files(root, plan["artifact_ids"], decision, plan)
    conflicts = [item for item in preview if item["exists"]]
    if conflicts and not args.force_existing:
        payload = {
            "ok": False,
            "conflicts": conflicts,
            "preview": preview,
            "error": "existing project files conflict; use --force-existing for explicit authorization",
            "message": "ERROR: scaffold conflicts detected",
        }
        emit(payload, args.json)
        return EXIT_CONFLICT
    if args.dry_run:
        payload = {"ok": True, "dry_run": True, "preview": preview, "conflicts": conflicts, "message": "Scaffold dry-run; no files changed"}
        emit(payload, args.json)
        return EXIT_OK

    outcomes = []
    try:
        for artifact in plan["artifact_ids"]:
            relative = preview_files(root, [artifact], decision, plan)[0]["relative_path"]
            target = safe_project_target(root, relative)
            content = artifact_content(artifact, decision, plan)
            import tempfile
            import os
            target.parent.mkdir(parents=True, exist_ok=True)
            fd, temp_name = tempfile.mkstemp(prefix=".tsa-", suffix=".tmp", dir=str(target.parent))
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, target)
            outcomes.append({
                "artifact": artifact,
                "relative_path": relative,
                "path": str(target),
                "status": "generated",
                "source_plan_id": plan["plan_id"],
                "source_decision_id": decision["decision_id"],
                "state_revision": state.revision,
                "timestamp": utc_now(),
            })
    except Exception as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: scaffold failed: {exc}"}
        emit(payload, args.json)
        return EXIT_ERROR

    def mutate(current: ProjectState) -> ProjectState:
        current.generation_outcomes.extend(outcomes)
        return current

    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except TSAConflictError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    payload = {"ok": True, "dry_run": False, "preview": preview, "outcomes": outcomes, "state_revision": updated.revision, "message": "Project foundation generated"}
    emit(payload, args.json)
    return EXIT_OK


def command_project_inspect(start: Path, as_json: bool) -> int:
    try:
        _, _, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, as_json)
        return EXIT_STATE_ERROR
    payload = {
        "ok": True,
        "project_id": state.project_id,
        "brainstorm_count": len(state.brainstorms),
        "decision_count": len(state.decisions),
        "plan_count": len(state.plans),
        "generation_outcomes": state.generation_outcomes,
        "message": "P2 project foundation state",
    }
    emit(payload, as_json)
    return EXIT_OK


def command_knowledge_import(start: Path, args: argparse.Namespace) -> int:
    try:
        _, state_file, state = current_state(start)
    except Exception as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    from .knowledge import KnowledgeError, content_hash, make_record, validate_reference_path
    if any(record["knowledge_id"] == args.id for record in state.knowledge_records):
        payload = {"ok": False, "error": f"duplicate knowledge ID: {args.id}", "message": "ERROR: duplicate knowledge ID"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    sha = None
    if args.document:
        try:
            document = validate_reference_path(Path(args.document))
            sha = content_hash(document)
        except KnowledgeError as exc:
            payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
            emit(payload, args.json)
            return EXIT_STATE_ERROR
    if args.scope == "SHARED" and not args.authorized:
        payload = {"ok": False, "error": "shared knowledge import requires explicit authorization", "message": "ERROR: unauthorized shared import"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    try:
        record = make_record(
            args.id, args.title, args.category, args.source, args.source_version,
            sha, state.project_id if args.scope == "PROJECT" else None,
            args.classification, args.applicability, args.exclusion, args.dependency,
            args.assumption, args.evidence, args.limitation, args.scope,
            "explicit-authorization" if args.authorized else None,
        )
    except KnowledgeError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if args.scope == "SHARED":
        payload = {"ok": False, "error": "ordinary import cannot create shared knowledge; use verify then promote", "message": "ERROR: shared promotion required"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR

    def mutate(current: ProjectState) -> ProjectState:
        current.knowledge_records.append(record)
        return current
    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except Exception as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    payload = {"ok": True, "knowledge_id": args.id, "scope": "PROJECT", "revision": record["revision"], "state_revision": updated.revision, "message": "Knowledge imported"}
    emit(payload, args.json)
    return EXIT_OK


def knowledge_record_from_store(state: ProjectState, knowledge_id: str, shared: bool) -> dict[str, Any]:
    if shared:
        from .knowledge import load_shared_store
        store = load_shared_store()
        for record in store["records"]:
            if record["knowledge_id"] == knowledge_id:
                return record
        raise TSAStateError(f"shared knowledge not found: {knowledge_id}")
    for record in state.knowledge_records:
        if record["knowledge_id"] == knowledge_id:
            return record
    raise TSAStateError(f"knowledge not found: {knowledge_id}")


def command_knowledge_list(start: Path, args: argparse.Namespace) -> int:
    try:
        _, _, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if args.shared:
        from .knowledge import load_shared_store
        records = load_shared_store()["records"]
    else:
        records = state.knowledge_records
    payload = {"ok": True, "records": records, "count": len(records), "message": f"{len(records)} knowledge record(s)"}
    emit(payload, args.json)
    return EXIT_OK


def command_knowledge_show(start: Path, args: argparse.Namespace) -> int:
    try:
        _, _, state = current_state(start)
        record = knowledge_record_from_store(state, args.knowledge_id, args.shared)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    payload = {"ok": True, "knowledge": record, "message": f"Knowledge: {args.knowledge_id}"}
    emit(payload, args.json)
    return EXIT_OK


def command_knowledge_verify(start: Path, args: argparse.Namespace) -> int:
    try:
        _, state_file, state = current_state(start)
        record = knowledge_record_from_store(state, args.knowledge_id, args.shared)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if record["revision"] != args.revision:
        payload = {"ok": False, "error": "stale knowledge revision", "message": "ERROR: stale knowledge revision"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    if args.shared:
        from .knowledge import load_shared_store, advance, write_shared_store
        store = load_shared_store()
        for index, item in enumerate(store["records"]):
            if item["knowledge_id"] == args.knowledge_id:
                try:
                    updated_record = advance(item, args.status, args.evidence)
                except Exception as exc:
                    payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
                    emit(payload, args.json)
                    return EXIT_STATE_ERROR
                store["records"][index] = updated_record
                store["revision"] += 1
                write_shared_store(store)
                payload = {"ok": True, "knowledge_id": args.knowledge_id, "status": args.status, "revision": updated_record["revision"], "message": f"Knowledge changed to {args.status}"}
                emit(payload, args.json)
                return EXIT_OK
    def mutate(current: ProjectState) -> ProjectState:
        target = next(item for item in current.knowledge_records if item["knowledge_id"] == args.knowledge_id)
        if target["revision"] != args.revision:
            raise TSAConflictError("stale knowledge revision")
        from .knowledge import advance
        advance(target, args.status, args.evidence)
        return current
    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except Exception as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    payload = {"ok": True, "knowledge_id": args.knowledge_id, "status": args.status, "state_revision": updated.revision, "message": f"Knowledge changed to {args.status}"}
    emit(payload, args.json)
    return EXIT_OK


def command_knowledge_search(start: Path, args: argparse.Namespace) -> int:
    from .knowledge import load_shared_store, search_records
    try:
        _, _, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    records = load_shared_store()["records"] if args.shared else state.knowledge_records
    results = search_records(records, args.query, max(1, min(args.limit, 50)))
    payload = {"ok": True, "query": args.query, "count": len(results), "results": results, "message": f"{len(results)} knowledge match(es)"}
    emit(payload, args.json)
    return EXIT_OK


def command_knowledge_promote(start: Path, args: argparse.Namespace) -> int:
    try:
        _, state_file, state = current_state(start)
        record = next(item for item in state.knowledge_records if item["knowledge_id"] == args.knowledge_id)
    except (TSAStateError, StopIteration):
        payload = {"ok": False, "error": "knowledge not found", "message": "ERROR: knowledge not found"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if record["revision"] != args.revision:
        payload = {"ok": False, "error": "stale knowledge revision", "message": "ERROR: stale knowledge revision"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    if not args.authorized:
        payload = {"ok": False, "error": "promotion requires explicit --authorized", "message": "ERROR: promotion not authorized"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if record["lifecycle_status"] not in {"ACCEPTED", "PROMOTED"}:
        payload = {"ok": False, "error": "knowledge must be ACCEPTED or PROMOTED before shared promotion", "message": "ERROR: invalid promotion state"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    from .knowledge import KnowledgeError, load_shared_store, transition, write_shared_store
    shared = load_shared_store()
    if any(item["knowledge_id"] == record["knowledge_id"] for item in shared["records"]):
        payload = {"ok": False, "error": "duplicate shared knowledge ID", "message": "ERROR: duplicate shared knowledge"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    promoted = json.loads(json.dumps(record))
    promoted["sharing_scope"] = "SHARED"
    promoted["authorization"] = "explicit-shared-promotion"
    try:
        promoted = transition(promoted, "PROMOTED")
    except KnowledgeError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    shared["records"].append(promoted)
    shared["revision"] += 1
    write_shared_store(shared)

    def mutate(current: ProjectState) -> ProjectState:
        target = next(item for item in current.knowledge_records if item["knowledge_id"] == args.knowledge_id)
        target["sharing_scope"] = "SHARED"
        target["authorization"] = "promoted-to-shared"
        target["revision"] += 1
        target["updated_at"] = utc_now()
        target["history"].append({"revision": target["revision"], "status": target["lifecycle_status"], "timestamp": target["updated_at"], "summary": "Reference promoted to shared knowledge"})
        return current
    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except Exception as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    payload = {"ok": True, "knowledge_id": args.knowledge_id, "status": "PROMOTED", "state_revision": updated.revision, "message": "Knowledge promoted"}
    emit(payload, args.json)
    return EXIT_OK


def command_knowledge_supersede(start: Path, args: argparse.Namespace) -> int:
    from .knowledge import load_shared_store, write_shared_store
    store = load_shared_store()
    old = next((item for item in store["records"] if item["knowledge_id"] == args.knowledge_id), None)
    replacement = next((item for item in store["records"] if item["knowledge_id"] == args.superseded_by), None)
    if old is None or replacement is None:
        payload = {"ok": False, "error": "knowledge or replacement not found", "message": "ERROR: supersession reference missing"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if old["revision"] != args.revision:
        payload = {"ok": False, "error": "stale knowledge revision", "message": "ERROR: stale knowledge revision"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    old["lifecycle_status"] = "SUPERSEDED"
    old["supersedes"] = args.superseded_by
    old["revision"] += 1
    old["updated_at"] = utc_now()
    old["history"].append({"revision": old["revision"], "status": "SUPERSEDED", "timestamp": old["updated_at"], "summary": f"Superseded by {args.superseded_by}"})
    store["revision"] += 1
    write_shared_store(store)
    payload = {"ok": True, "knowledge_id": args.knowledge_id, "superseded_by": args.superseded_by, "status": "SUPERSEDED", "message": "Knowledge superseded"}
    emit(payload, args.json)
    return EXIT_OK


def command_knowledge_retire(start: Path, args: argparse.Namespace) -> int:
    from .knowledge import load_shared_store, write_shared_store
    store = load_shared_store()
    record = next((item for item in store["records"] if item["knowledge_id"] == args.knowledge_id), None)
    if record is None:
        payload = {"ok": False, "error": "knowledge not found", "message": "ERROR: knowledge not found"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if record["revision"] != args.revision:
        payload = {"ok": False, "error": "stale knowledge revision", "message": "ERROR: stale knowledge revision"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    record["lifecycle_status"] = "RETIRED"
    record["revision"] += 1
    record["updated_at"] = utc_now()
    record["history"].append({"revision": record["revision"], "status": "RETIRED", "timestamp": record["updated_at"], "summary": "Knowledge retired"})
    store["revision"] += 1
    write_shared_store(store)
    payload = {"ok": True, "knowledge_id": args.knowledge_id, "status": "RETIRED", "message": "Knowledge retired"}
    emit(payload, args.json)
    return EXIT_OK


def command_knowledge_reuse(start: Path, args: argparse.Namespace) -> int:
    try:
        _, state_file, state = current_state(start)
        record = knowledge_record_from_store(state, args.knowledge_id, args.shared)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    if record["sharing_scope"] != "SHARED" or record["lifecycle_status"] not in {"PROMOTED", "ACCEPTED"}:
        payload = {"ok": False, "error": "knowledge is not reusable in promoted/accepted shared scope", "message": "ERROR: knowledge not reusable"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    reuse_record = {
        "reuse_id": str(uuid.uuid4()),
        "project_id": state.project_id,
        "knowledge_id": record["knowledge_id"],
        "source_revision": record["revision"],
        "sharing_scope": "SHARED",
        "evidence": list(args.evidence),
        "created_at": utc_now(),
    }
    def mutate(current: ProjectState) -> ProjectState:
        current.knowledge_reuses.append(reuse_record)
        return current
    try:
        updated = mutate_project_state(state_file, state.revision, mutate)
    except Exception as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_CONFLICT
    payload = {"ok": True, "reuse_id": reuse_record["reuse_id"], "knowledge_id": args.knowledge_id, "project_id": state.project_id, "state_revision": updated.revision, "message": "Knowledge reuse recorded"}
    emit(payload, args.json)
    return EXIT_OK


def command_impact_analyze(start: Path, args: argparse.Namespace) -> int:
    try:
        root, _, _ = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    from .validation import changed_file_dependencies
    dependencies = changed_file_dependencies(root, args.changed)
    payload = {"ok": True, "changed_files": args.changed, "criticality": args.criticality, "direct_dependencies": dependencies["direct"], "declared_dependencies": dependencies["declared"], "inferred_dependencies": dependencies["inferred"], "unknown_dependencies": dependencies["unknown"], "message": "Change impact analyzed"}
    emit(payload, args.json)
    return EXIT_OK


def command_validate_plan(start: Path, args: argparse.Namespace) -> int:
    try:
        root, _, _ = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    from .validation import plan_validation
    plan = plan_validation(root, args.changed, args.criticality)
    emit(plan, args.json)
    return EXIT_OK if plan["status"] == "PASS" else EXIT_STATE_ERROR


def command_validate_run(start: Path, args: argparse.Namespace) -> int:
    try:
        root, _, _ = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    import shlex
    results = []
    from .validation import run_validation, ValidationError
    for command in args.trusted_commands:
        try:
            argv = shlex.split(command, posix=(sys.platform != "win"))
        except ValueError as exc:
            payload = {"ok": False, "error": f"unsafe command syntax: {exc}", "message": "ERROR: unsafe command"}
            emit(payload, args.json)
            return EXIT_STATE_ERROR
        try:
            results.append(run_validation(root, argv))
        except ValidationError as exc:
            payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
            emit(payload, args.json)
            return EXIT_STATE_ERROR
    failed = [item for item in results if item["status"] != "PASS"]
    payload = {"ok": not failed, "status": "PASS" if not failed else "FAIL", "results": results, "changed_files": args.changed, "message": "Targeted validation passed" if not failed else "Targeted validation failed"}
    emit(payload, args.json)
    return EXIT_OK if not failed else EXIT_ERROR


def command_agent_discover(start: Path, as_json: bool) -> int:
    try:
        root, _, state = current_state(start)
        project = {
            "project_id": state.project_id,
            "repository_path": str(root),
            "schema_version": state.schema_version,
            "revision": state.revision,
        }
    except TSAStateError:
        project = None
    from .adapters import discovery_payload
    payload = discovery_payload(project)
    emit(payload, as_json)
    return EXIT_OK


def command_agent_context(start: Path, args: argparse.Namespace) -> int:
    try:
        root, _, state = current_state(start)
    except TSAStateError as exc:
        payload = {"ok": False, "error": str(exc), "message": f"ERROR: {exc}"}
        emit(payload, args.json)
        return EXIT_STATE_ERROR
    context_args = argparse.Namespace(
        task=args.task,
        session=args.session,
        mode=args.mode,
        changed_file=[],
        brainstorm=None,
        decision=None,
        knowledge=args.knowledge,
        json=args.json,
    )
    return command_context_prepare(start, context_args)


def command_agent_handoff(start: Path, args: argparse.Namespace) -> int:
    handoff_args = argparse.Namespace(
        task=args.task,
        session=args.session,
        output=args.output,
        brainstorm=None,
        decision=None,
        plan=None,
        knowledge=[],
        json=args.json,
    )
    return command_handoff_create(start, handoff_args)


def command_mcp_manifest(as_json: bool) -> int:
    from .adapters import mcp_tool_manifest
    emit(mcp_tool_manifest(), as_json)
    return EXIT_OK


def command_release_matrix(as_json: bool) -> int:
    from .release import compatibility_matrix
    payload = {"ok": True, **compatibility_matrix()}
    emit(payload, as_json)
    return EXIT_OK


def command_release_integrity(root: str, as_json: bool) -> int:
    from .release import staged_integrity
    report = staged_integrity(Path(root).resolve())
    payload = {"ok": bool(report["ok"]), **report}
    emit(payload, as_json)
    return EXIT_OK if payload["ok"] else EXIT_STATE_ERROR


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    start = Path.cwd()
    as_json = bool(getattr(args, "json", False))

    if args.command == "version":
        return command_version(as_json)
    if args.command == "doctor":
        return command_doctor(start, as_json)
    if args.command == "init":
        return command_init(start, as_json)
    if args.command == "status":
        return command_status(start, as_json)

    if args.command == "session":
        if args.session_command == "create":
            return command_session_create(start, args)
        if args.session_command == "list":
            return command_session_list(start, args.json)
        if args.session_command == "show":
            return command_session_show(start, args.session_id, args.json)
        if args.session_command == "resume":
            return command_session_resume(start, args.session_id, args.json)
        if args.session_command == "close":
            return command_session_close(start, args.session_id, args.json)

    if args.command == "task":
        if args.task_command == "create":
            return command_task_create(start, args)
        if args.task_command == "show":
            return command_task_show(start, args.task_id, args.json)
        if args.task_command == "update":
            return command_task_update(start, args)

    if args.command == "context":
        if args.context_command == "prepare":
            return command_context_prepare(start, args)

    if args.command == "handoff":
        if args.handoff_command == "create":
            return command_handoff_create(start, args)
        if args.handoff_command == "inspect":
            return command_handoff_inspect(start, args.handoff_file, args.json)

    if args.command == "brainstorm":
        if args.brainstorm_command == "create":
            return command_brainstorm_create(start, args)
        if args.brainstorm_command == "list":
            return command_brainstorm_list(start, args.json)
        if args.brainstorm_command == "show":
            return command_brainstorm_show(start, args.brainstorm_id, args.json)
        if args.brainstorm_command == "evaluate":
            return command_brainstorm_evaluate(start, args)
        if args.brainstorm_command == "decide":
            return command_brainstorm_decide(start, args)

    if args.command == "project":
        if args.project_command == "plan":
            return command_project_plan(start, args)
        if args.project_command == "scaffold":
            return command_project_scaffold(start, args)
        if args.project_command == "inspect":
            return command_project_inspect(start, args.json)

    if args.command == "knowledge":
        if args.knowledge_command == "import":
            return command_knowledge_import(start, args)
        if args.knowledge_command == "list":
            return command_knowledge_list(start, args)
        if args.knowledge_command == "show":
            return command_knowledge_show(start, args)
        if args.knowledge_command == "search":
            return command_knowledge_search(start, args)
        if args.knowledge_command == "verify":
            return command_knowledge_verify(start, args)
        if args.knowledge_command == "promote":
            return command_knowledge_promote(start, args)
        if args.knowledge_command == "supersede":
            return command_knowledge_supersede(start, args)
        if args.knowledge_command == "retire":
            return command_knowledge_retire(start, args)
        if args.knowledge_command == "reuse":
            return command_knowledge_reuse(start, args)

    if args.command == "impact":
        return command_impact_analyze(start, args)

    if args.command == "validate":
        if args.validate_command == "plan":
            return command_validate_plan(start, args)
        if args.validate_command == "run":
            return command_validate_run(start, args)

    if args.command == "agent":
        if args.agent_command == "discover":
            return command_agent_discover(start, args.json)
        if args.agent_command == "context":
            return command_agent_context(start, args)
        if args.agent_command == "handoff":
            return command_agent_handoff(start, args)

    if args.command == "mcp":
        if args.mcp_command == "manifest":
            return command_mcp_manifest(args.json)

    if args.command == "release":
        if args.release_command == "matrix":
            return command_release_matrix(args.json)
        if args.release_command == "integrity":
            return command_release_integrity(args.root, args.json)

    parser.print_help(sys.stderr)
    return EXIT_ERROR


if __name__ == "__main__":
    raise SystemExit(main())
