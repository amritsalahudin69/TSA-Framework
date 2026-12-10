from __future__ import annotations

import json
import os
import tempfile
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


STATE_DIR_NAME = ".tsa"
STATE_FILE_NAME = "project.json"
SCHEMA_VERSION = 4


class TSAStateError(Exception):
    pass


class TSAConflictError(TSAStateError):
    pass


@dataclass
class ProjectState:
    schema_version: int
    project_id: str
    repository_path: str
    created_at: str
    current_session_id: str | None
    revision: int
    sessions: list[dict[str, Any]]
    tasks: list[dict[str, Any]]
    brainstorms: list[dict[str, Any]]
    decisions: list[dict[str, Any]]
    plans: list[dict[str, Any]]
    generation_outcomes: list[dict[str, Any]]
    knowledge_records: list[dict[str, Any]]
    knowledge_reuses: list[dict[str, Any]]

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "ProjectState":
        if not isinstance(value, dict):
            raise TSAStateError("state root must be a JSON object")
        source_schema = value.get("schema_version")
        if source_schema == 1:
            return cls.migrate_v1(value)
        if source_schema == 2:
            return cls.migrate_v2(value)
        if source_schema == 3:
            return cls.migrate_v3(value)
        if source_schema != SCHEMA_VERSION:
            raise TSAStateError(
                f"unsupported state schema: expected {SCHEMA_VERSION}, "
                f"found {source_schema!r}"
            )
        required = (
            "project_id",
            "repository_path",
            "created_at",
            "current_session_id",
            "revision",
            "sessions",
            "tasks",
            "brainstorms",
            "decisions",
            "plans",
            "generation_outcomes",
            "knowledge_records",
            "knowledge_reuses",
        )
        missing = [key for key in required if key not in value]
        if missing:
            raise TSAStateError("malformed state; missing: " + ", ".join(missing))
        if not isinstance(value["project_id"], str):
            raise TSAStateError("project_id must be a string")
        try:
            uuid.UUID(value["project_id"])
        except (ValueError, AttributeError, TypeError) as exc:
            raise TSAStateError("project_id must be a UUID") from exc
        if not isinstance(value["repository_path"], str):
            raise TSAStateError("repository_path must be a string")
        if not isinstance(value["created_at"], str):
            raise TSAStateError("created_at must be a string")
        if value["current_session_id"] is not None and not isinstance(
            value["current_session_id"], str
        ):
            raise TSAStateError("current_session_id must be a string or null")
        if not isinstance(value["tasks"], list) or not all(
            isinstance(task, dict) for task in value["tasks"]
        ):
            raise TSAStateError("tasks must be an array of objects")
        if not isinstance(value["sessions"], list) or not all(
            isinstance(session, dict) for session in value["sessions"]
        ):
            raise TSAStateError("sessions must be an array of objects")
        if not isinstance(value["revision"], int) or isinstance(value["revision"], bool):
            raise TSAStateError("revision must be an integer")
        if value["revision"] < 1:
            raise TSAStateError("revision must be at least 1")
        for field in ("brainstorms", "decisions", "plans", "generation_outcomes",
                      "knowledge_records", "knowledge_reuses"):
            if not isinstance(value[field], list) or not all(
                isinstance(item, dict) for item in value[field]
            ):
                raise TSAStateError(f"{field} must be an array of objects")
        return cls(
            schema_version=SCHEMA_VERSION,
            project_id=value["project_id"],
            repository_path=value["repository_path"],
            created_at=value["created_at"],
            current_session_id=value["current_session_id"],
            revision=value["revision"],
            sessions=value["sessions"],
            tasks=value["tasks"],
            brainstorms=value["brainstorms"],
            decisions=value["decisions"],
            plans=value["plans"],
            generation_outcomes=value["generation_outcomes"],
            knowledge_records=value["knowledge_records"],
            knowledge_reuses=value["knowledge_reuses"],
        )

    @classmethod
    def migrate_v1(cls, value: dict[str, Any]) -> "ProjectState":
        required = ("project_id", "repository_path", "created_at", "current_session_id", "tasks")
        missing = [key for key in required if key not in value]
        if missing:
            raise TSAStateError("malformed P0 state; missing: " + ", ".join(missing))
        if not isinstance(value["tasks"], list) or not all(
            isinstance(task, dict) for task in value["tasks"]
        ):
            raise TSAStateError("malformed P0 state; tasks must be an array of objects")
        return cls(
            schema_version=SCHEMA_VERSION,
            project_id=value["project_id"],
            repository_path=value["repository_path"],
            created_at=value["created_at"],
            current_session_id=value["current_session_id"],
            revision=1,
            sessions=[],
            tasks=value["tasks"],
            brainstorms=[],
            decisions=[],
            plans=[],
            generation_outcomes=[],
            knowledge_records=[],
            knowledge_reuses=[],
        )

    @classmethod
    def migrate_v2(cls, value: dict[str, Any]) -> "ProjectState":
        required = ("project_id", "repository_path", "created_at", "current_session_id", "revision", "sessions", "tasks")
        missing = [key for key in required if key not in value]
        if missing:
            raise TSAStateError("malformed P1 state; missing: " + ", ".join(missing))
        for field in ("sessions", "tasks"):
            if not isinstance(value[field], list) or not all(isinstance(item, dict) for item in value[field]):
                raise TSAStateError(f"malformed P1 state; {field} must be an array of objects")
        return cls(
            schema_version=SCHEMA_VERSION,
            project_id=value["project_id"],
            repository_path=value["repository_path"],
            created_at=value["created_at"],
            current_session_id=value["current_session_id"],
            revision=value["revision"],
            sessions=value["sessions"],
            tasks=value["tasks"],
            brainstorms=[],
            decisions=[],
            plans=[],
            generation_outcomes=[],
            knowledge_records=[],
            knowledge_reuses=[],
        )

    @classmethod
    def migrate_v3(cls, value: dict[str, Any]) -> "ProjectState":
        required = (
            "project_id", "repository_path", "created_at", "current_session_id",
            "revision", "sessions", "tasks", "brainstorms", "decisions", "plans",
            "generation_outcomes",
        )
        missing = [key for key in required if key not in value]
        if missing:
            raise TSAStateError("malformed P2 state; missing: " + ", ".join(missing))
        return cls(
            schema_version=SCHEMA_VERSION,
            project_id=value["project_id"],
            repository_path=value["repository_path"],
            created_at=value["created_at"],
            current_session_id=value["current_session_id"],
            revision=value["revision"],
            sessions=value["sessions"],
            tasks=value["tasks"],
            brainstorms=value["brainstorms"],
            decisions=value["decisions"],
            plans=value["plans"],
            generation_outcomes=value["generation_outcomes"],
            knowledge_records=[],
            knowledge_reuses=[],
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "project_id": self.project_id,
            "repository_path": self.repository_path,
            "created_at": self.created_at,
            "current_session_id": self.current_session_id,
            "revision": self.revision,
            "sessions": self.sessions,
            "tasks": self.tasks,
            "brainstorms": self.brainstorms,
            "decisions": self.decisions,
            "plans": self.plans,
            "generation_outcomes": self.generation_outcomes,
            "knowledge_records": self.knowledge_records,
            "knowledge_reuses": self.knowledge_reuses,
        }


def find_repository_root(start: Path) -> Path:
    current = start.resolve()
    if not current.is_dir():
        current = current.parent
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            return candidate
    return current


def find_project_state(start: Path) -> tuple[Path, Path] | None:
    current = start.resolve()
    if not current.is_dir():
        current = current.parent
    for candidate in (current, *current.parents):
        state_file = candidate / STATE_DIR_NAME / STATE_FILE_NAME
        if state_file.is_file():
            return candidate, state_file
    return None


def state_path(repository_root: Path) -> Path:
    return repository_root / STATE_DIR_NAME / STATE_FILE_NAME


def load_project_state(state_file: Path) -> ProjectState:
    try:
        value = json.loads(state_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise TSAStateError(
            f"malformed state JSON at {state_file}: line {exc.lineno}, "
            f"column {exc.colno}"
        ) from exc
    except OSError as exc:
        raise TSAStateError(f"cannot read state at {state_file}: {exc}") from exc
    state = ProjectState.from_dict(value)
    if value.get("schema_version") in (1, 2, 3):
        backup_legacy_state(state_file, value)
        write_project_state_atomic(state_file, state)
    return state


def backup_legacy_state(state_file: Path, value: dict[str, Any]) -> Path:
    backup_dir = state_file.parent / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    source_schema = value.get("schema_version")
    backup = backup_dir / f"project-v{source_schema}-{stamp}.json"
    fd, temp_name = tempfile.mkstemp(prefix="backup.", suffix=".tmp", dir=str(backup_dir))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(value, handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, backup)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise
    return backup


def write_project_state_atomic(state_file: Path, state: ProjectState) -> None:
    state_file.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(
        prefix="project.",
        suffix=".tmp",
        dir=str(state_file.parent),
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(state.to_dict(), handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, state_file)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def mutate_project_state(
    state_file: Path,
    expected_revision: int,
    mutator,
) -> ProjectState:
    current = load_project_state(state_file)
    if current.revision != expected_revision:
        raise TSAConflictError(
            f"state revision conflict: expected {expected_revision}, "
            f"current {current.revision}"
        )
    updated = mutator(current)
    updated = ProjectState(
        schema_version=SCHEMA_VERSION,
        project_id=updated.project_id,
        repository_path=updated.repository_path,
        created_at=updated.created_at,
        current_session_id=updated.current_session_id,
        revision=current.revision + 1,
        sessions=updated.sessions,
        tasks=updated.tasks,
        brainstorms=updated.brainstorms,
        decisions=updated.decisions,
        plans=updated.plans,
        generation_outcomes=updated.generation_outcomes,
        knowledge_records=updated.knowledge_records,
        knowledge_reuses=updated.knowledge_reuses,
    )
    write_project_state_atomic(state_file, updated)
    return updated
