from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


SHARED_SCHEMA = 1
LIFECYCLE = {
    "CAPTURED": {"CLASSIFIED", "REJECTED"},
    "CLASSIFIED": {"VERIFIED", "REJECTED"},
    "VERIFIED": {"TRIAL", "REJECTED"},
    "TRIAL": {"ACCEPTED", "REJECTED", "VERIFIED"},
    "ACCEPTED": {"PROMOTED", "SUPERSEDED", "RETIRED", "REJECTED"},
    "PROMOTED": {"SUPERSEDED", "RETIRED"},
    "REJECTED": {"CAPTURED"},
    "SUPERSEDED": {"RETIRED"},
    "RETIRED": set(),
}
CLASSIFICATIONS = {"FACT", "INFERENCE", "HYPOTHESIS", "PRACTICE"}


class KnowledgeError(Exception):
    pass


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def shared_store_path() -> Path:
    override = os.environ.get("TSA_SHARED_KNOWLEDGE_DIR")
    if override:
        return (Path(override).expanduser().resolve() / "knowledge.json")
    return (Path.home() / ".tsa" / "shared" / "knowledge.json").resolve()


def atomic_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix="knowledge.", suffix=".tmp", dir=str(path.parent))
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


def load_shared_store() -> dict[str, Any]:
    path = shared_store_path()
    if not path.is_file():
        return {"schema_version": SHARED_SCHEMA, "revision": 1, "records": []}
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise KnowledgeError(f"malformed shared knowledge store: {exc}") from exc
    if not isinstance(value, dict):
        raise KnowledgeError("shared knowledge store root must be an object")
    if value.get("schema_version") != SHARED_SCHEMA:
        raise KnowledgeError(f"unsupported shared knowledge schema: {value.get('schema_version')!r}")
    if not isinstance(value.get("records"), list):
        raise KnowledgeError("shared knowledge records must be an array")
    return value


def write_shared_store(store: dict[str, Any]) -> None:
    atomic_json(shared_store_path(), store)


def content_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_reference_path(path: Path) -> Path:
    resolved = path.expanduser().resolve()
    if not resolved.is_file():
        raise KnowledgeError(f"knowledge source document not found: {resolved}")
    return resolved


def make_record(
    knowledge_id: str,
    title: str,
    category: str,
    source: str,
    source_version: str | None,
    content_sha256: str | None,
    origin_project_id: str | None,
    evidence_class: str,
    applicability: list[str],
    exclusions: list[str],
    dependencies: list[str],
    assumptions: list[str],
    evidence: list[str],
    limitations: list[str],
    sharing_scope: str,
    authorization: str | None,
) -> dict[str, Any]:
    if evidence_class not in CLASSIFICATIONS:
        raise KnowledgeError(f"invalid evidence classification: {evidence_class}")
    if sharing_scope not in {"PROJECT", "SHARED"}:
        raise KnowledgeError("sharing scope must be PROJECT or SHARED")
    timestamp = utc_now()
    return {
        "knowledge_id": knowledge_id,
        "title": title,
        "category": category,
        "source": source,
        "source_version": source_version,
        "content_sha256": content_sha256,
        "origin_project_id": origin_project_id,
        "evidence_class": evidence_class,
        "applicability": applicability,
        "exclusions": exclusions,
        "dependencies": dependencies,
        "assumptions": assumptions,
        "verification_evidence": evidence,
        "limitations": limitations,
        "lifecycle_status": "CAPTURED",
        "revision": 1,
        "sharing_scope": sharing_scope,
        "authorization": authorization,
        "related_knowledge": [],
        "supersedes": None,
        "created_at": timestamp,
        "updated_at": timestamp,
        "history": [{"revision": 1, "status": "CAPTURED", "timestamp": timestamp, "summary": "Knowledge captured"}],
    }


def transition(record: dict[str, Any], status: str, evidence: list[str] | None = None) -> dict[str, Any]:
    old = record["lifecycle_status"]
    if status not in LIFECYCLE:
        raise KnowledgeError(f"unknown lifecycle status: {status}")
    if status not in LIFECYCLE[old]:
        raise KnowledgeError(f"invalid knowledge transition: {old} -> {status}")
    if status in {"VERIFIED", "TRIAL", "ACCEPTED", "PROMOTED"}:
        if not record["verification_evidence"]:
            raise KnowledgeError(f"{status} requires verification evidence")
    record["lifecycle_status"] = status
    if evidence:
        record["verification_evidence"] = list(dict.fromkeys(record["verification_evidence"] + evidence))
    record["revision"] += 1
    record["updated_at"] = utc_now()
    record["history"].append({
        "revision": record["revision"],
        "status": status,
        "timestamp": record["updated_at"],
        "summary": "Knowledge lifecycle changed",
    })
    return record


def advance(record: dict[str, Any], target: str, evidence: list[str] | None = None) -> dict[str, Any]:
    sequence = ["CLASSIFIED", "VERIFIED", "TRIAL", "ACCEPTED", "PROMOTED"]
    if target not in sequence:
        raise KnowledgeError(f"unsupported verification target: {target}")
    current = record["lifecycle_status"]
    while sequence.count(target) and record["lifecycle_status"] != target:
        if record["lifecycle_status"] == "CAPTURED":
            record = transition(record, "CLASSIFIED")
        elif record["lifecycle_status"] == "CLASSIFIED":
            record = transition(record, "VERIFIED", evidence)
        elif record["lifecycle_status"] == "VERIFIED" and target in {"TRIAL", "ACCEPTED"}:
            record = transition(record, "TRIAL", evidence)
        elif record["lifecycle_status"] == "TRIAL" and target == "ACCEPTED":
            record = transition(record, "ACCEPTED", evidence)
        elif record["lifecycle_status"] == "REJECTED":
            raise KnowledgeError("rejected knowledge requires capture/revision before verification")
        else:
            break
    return record


def search_records(records: Iterable[dict[str, Any]], query: str, limit: int = 10) -> list[dict[str, Any]]:
    terms = [term.lower() for term in query.lower().split() if term]
    ranked = []
    for record in records:
        if record["lifecycle_status"] in {"REJECTED", "RETIRED"}:
            continue
        searchable = " ".join([
            record["title"],
            record["category"],
            record["source"],
            " ".join(record["applicability"]),
            " ".join(record["exclusions"]),
        ]).lower()
        score = sum(searchable.count(term) for term in terms)
        if terms and score == 0:
            continue
        ranked.append((score, record))
    ranked.sort(key=lambda item: (-item[0], item[1]["knowledge_id"]))
    return [record for _, record in ranked[:limit]]
