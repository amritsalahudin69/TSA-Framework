from __future__ import annotations

from pathlib import Path
from typing import Any


ARTIFACT_NAMES = {
    "agents": "AGENTS.md",
    "readme": "README.md",
    "brief": "PROJECT_BRIEF.md",
    "architecture": "ARCHITECTURE.md",
    "blueprint": "PRODUCTION_BLUEPRINT.md",
    "dataflow": "DATA_FLOW.md",
    "roadmap": "ROADMAP.md",
    "milestones": "MILESTONES.md",
    "current": "CURRENT_STATE.md",
    "acceptance": "ACCEPTANCE_CRITERIA.md",
    "dependencies": "DEPENDENCY_MAP.md",
    "erd": "ERD.md",
    "plan": "IMPLEMENTATION_PLAN.md",
}


def safe_project_target(project_root: Path, relative_path: str) -> Path:
    target = (project_root / relative_path).resolve()
    root = project_root.resolve()
    if target == root or root not in target.parents:
        raise ValueError("unsafe artifact path outside project root")
    return target


def artifact_content(
    artifact: str,
    decision: dict[str, Any] | None,
    plan: dict[str, Any],
) -> str:
    if artifact not in ARTIFACT_NAMES:
        raise ValueError(f"unsupported artifact: {artifact}")
    name = ARTIFACT_NAMES[artifact]
    reason = decision["reason"] if decision else "Not yet approved"
    evidence = decision["supporting_evidence"] if decision else []
    requirements = plan["requirements"]
    assumptions = plan["assumptions"]
    blocks = plan["blockers"]
    evidence_text = "\n".join(f"- {item}" for item in evidence) or "- None recorded"
    requirements_text = "\n".join(f"- {item}" for item in requirements) or "- None recorded"
    assumptions_text = "\n".join(f"- {item}" for item in assumptions) or "- None recorded"
    blockers_text = "\n".join(f"- {item}" for item in blocks) or "- None"

    if artifact == "erd":
        entities = plan["entities"]
        relationships = plan["relationships"]
        entity_text = "\n".join(f"- {item}" for item in entities) or "- None"
        relationship_text = "\n".join(f"- {item}" for item in relationships) or "- None"
        return (
            f"# Entity Relationship Diagram\n\n"
            f"This ERD is generated only because relational entities and relationships were approved.\n\n"
            f"## Entities\n{entity_text}\n\n## Relationships\n{relationship_text}\n"
        )

    return (
        f"# {name[:-3].replace('_', ' ').title()}\n\n"
        f"## Approved Direction\n{reason}\n\n"
        f"## Requirements\n{requirements_text}\n\n"
        f"## Assumptions\n{assumptions_text}\n\n"
        f"## Blockers\n{blockers_text}\n\n"
        f"## Supporting Evidence\n{evidence_text}\n"
    )


def preview_files(
    project_root: Path,
    artifact_ids: list[str],
    decision: dict[str, Any] | None,
    plan: dict[str, Any],
) -> list[dict[str, Any]]:
    preview = []
    for artifact in artifact_ids:
        relative = ARTIFACT_NAMES[artifact]
        target = safe_project_target(project_root, relative)
        preview.append({
            "artifact": artifact,
            "path": str(target),
            "relative_path": relative,
            "exists": target.is_file(),
            "action": "modify" if target.is_file() else "create",
        })
    return preview
