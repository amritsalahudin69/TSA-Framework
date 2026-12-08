#!/usr/bin/env python3
"""Deterministic health and routing checks for the TSA Prompting Contract."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]

MODES = {
    0: ("MODE_0_DIRECT.md", "Direct"),
    1: ("MODE_1_MICRO_PATCH.md", "Micro Patch"),
    2: ("MODE_2_FEATURE_PATCH.md", "Feature Patch"),
    3: ("MODE_3_FOUNDATION.md", "Architecture / Foundation"),
    4: ("MODE_4_REVIEW.md", "Review Only"),
}

REQUIRED_RUNTIME = (
    "runtime/MODE_SELECTOR.md",
    "runtime/BOOT.md",
    "runtime/EXECUTION.md",
    "runtime/DEBUG_LOOP.md",
    "runtime/KNOWLEDGE_UPDATE.md",
    "runtime/SHUTDOWN.md",
)

REQUIRED_ROOT = (
    "README_FIRST.md",
    "README for agent.md",
    "README.md",
    "last! AI CONTRACT.md",
    "PATCH_MANIFEST.md",
)

SPRINT_NAMES = tuple(
    f"# Sprint {number} "
    for number in range(10)
)


def repository_root(path: Path | None = None) -> Path:
    return (path or ROOT).resolve()


def check_files(root: Path, files: Iterable[str]) -> list[str]:
    return [f"missing required file: {path}" for path in files if not (root / path).is_file()]


def check_sprints(root: Path) -> list[str]:
    errors = []
    for prefix in SPRINT_NAMES:
        matches = [path for path in root.glob(f"{prefix}*.md") if path.is_file()]
        if not matches:
            errors.append(f"missing required Sprint document with prefix: {prefix}")
    return errors


def check_contract(root: Path) -> tuple[list[str], list[str]]:
    errors = []
    warnings = []
    contract = root / "last! AI CONTRACT.md"
    if contract.is_file():
        text = contract.read_text(encoding="utf-8")
        agreements = re.findall(r"^# AGREEMENT (\d{2})", text, flags=re.MULTILINE)
        if len(agreements) != 50:
            errors.append(f"AI Contract must contain 50 agreements; found {len(agreements)}")
        if set(agreements) != {f"{number:02d}" for number in range(1, 51)}:
            errors.append("AI Contract agreement numbering is incomplete or duplicated")
        if "MAX_DEBUG_LOOP = 5" not in (root / "runtime/DEBUG_LOOP.md").read_text(encoding="utf-8"):
            warnings.append("runtime/DEBUG_LOOP.md does not declare MAX_DEBUG_LOOP = 5")
    return errors, warnings


def check_modes(root: Path) -> tuple[list[str], list[str]]:
    errors = []
    warnings = []
    selector = root / "prompt/PROMPT_SELECTOR.md"
    if not selector.is_file():
        errors.append("missing required file: prompt/PROMPT_SELECTOR.md")
        return errors, warnings

    text = selector.read_text(encoding="utf-8")
    for mode, (filename, label) in MODES.items():
        prompt = root / "prompt" / filename
        if not prompt.is_file():
            errors.append(f"missing prompt template for Mode {mode}: {prompt.relative_to(root)}")
            continue
        if not prompt.read_text(encoding="utf-8").strip():
            errors.append(f"prompt template is empty: prompt/{filename}")
        mapping = rf"Mode {mode}\s*→\s*{re.escape(filename)}"
        if not re.search(mapping, text):
            warnings.append(f"prompt selector has no explicit Mode {mode} → {filename} mapping")
        runtime = root / "runtime/MODE_SELECTOR.md"
        if runtime.is_file() and f"Mode {mode}" not in runtime.read_text(encoding="utf-8"):
            warnings.append(f"runtime mode selector has no Mode {mode} section")
    return errors, warnings


def check_locked_sources(root: Path) -> list[str]:
    errors = []
    locked = [
        "README_FIRST.md",
        "README for agent.md",
        "README.md",
        "last! AI CONTRACT.md",
        "PATCH_MANIFEST.md",
        *REQUIRED_RUNTIME,
        "prompt/PROMPT_SELECTOR.md",
        *(f"prompt/{filename}" for _, (filename, _) in MODES.items()),
    ]
    for path in locked:
        full = root / path
        if not full.is_file():
            continue
        text = full.read_text(encoding="utf-8", errors="replace")
        if "Status" in text and "LOCKED" not in text:
            errors.append(f"LOCKED source has no LOCKED status marker: {path}")
    return errors


def check_skill_package(root: Path) -> list[str]:
    errors = []
    skill = root / "SKILL.md"
    if not skill.is_file():
        return ["missing required skill file: SKILL.md"]

    text = skill.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "name: tsaframework" not in text[:300]:
        errors.append("SKILL.md is missing valid tsaframework metadata")
    if "description:" not in text[:300]:
        errors.append("SKILL.md is missing description metadata")
    for phase in (
        "USER REQUEST",
        "MODE SELECTION",
        "CONTEXT LOADING",
        "APPLICABLE SPRINT REQUIREMENTS",
        "IMPLEMENTATION",
        "VALIDATION",
        "DEBUG LOOP",
        "KNOWLEDGE EVOLUTION",
        "GOVERNANCE",
        "SHUTDOWN",
    ):
        if phase not in text:
            errors.append(f"SKILL.md lifecycle is missing: {phase}")

    if "MAX_DEBUG_LOOP = 5" not in (root / "runtime" / "DEBUG_LOOP.md").read_text(
        encoding="utf-8",
        errors="replace",
    ):
        errors.append("packaged runtime does not preserve MAX_DEBUG_LOOP = 5")

    source_map = root / "SOURCE_CAPABILITY_MAP.md"
    if not source_map.is_file():
        errors.append("missing required source-to-capability map: SOURCE_CAPABILITY_MAP.md")
    else:
        map_text = source_map.read_text(encoding="utf-8")
        for sprint in range(10):
            if f"Sprint {sprint}" not in map_text:
                errors.append(f"SOURCE_CAPABILITY_MAP.md is missing Sprint {sprint}")

    return errors


def health(root: Path) -> dict:
    errors = []
    warnings = []
    errors.extend(check_files(root, REQUIRED_ROOT))
    errors.extend(check_files(root, REQUIRED_RUNTIME))
    errors.extend(check_sprints(root))
    contract_errors, contract_warnings = check_contract(root)
    mode_errors, mode_warnings = check_modes(root)
    errors.extend(contract_errors)
    errors.extend(mode_errors)
    warnings.extend(contract_warnings)
    warnings.extend(mode_warnings)
    errors.extend(check_locked_sources(root))
    return {"ok": not errors, "errors": errors, "warnings": warnings}


def select_mode(mode: int) -> dict:
    if mode not in MODES:
        return {"ok": False, "error": f"invalid mode {mode}; expected 0-4"}
    filename, label = MODES[mode]
    prompt_path = str(ROOT / "prompt" / filename)
    return {
        "ok": True,
        "mode": mode,
        "label": label,
        "prompt_template": prompt_path,
    }


def print_report(report: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(report, indent=2))
        return
    if report.get("ok"):
        print("TSA Prompting Contract health: PASS")
    else:
        print("TSA Prompting Contract health: FAIL")
    for error in report.get("errors", []):
        print(f"ERROR: {error}")
    for warning in report.get("warnings", []):
        print(f"WARNING: {warning}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    health_parser = subparsers.add_parser("health", help="validate repository contracts")
    health_parser.add_argument("--root", type=Path, default=ROOT)
    health_parser.add_argument("--json", action="store_true")

    mode_parser = subparsers.add_parser("mode", help="resolve a runtime mode")
    mode_parser.add_argument("number", type=int, choices=range(5))
    mode_parser.add_argument("--json", action="store_true")

    package_parser = subparsers.add_parser("package", help="validate an staged skill package")
    package_parser.add_argument(
        "--root",
        type=Path,
        default=ROOT / "skills" / "tsaframework",
    )
    package_parser.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    if args.command == "health":
        report = health(repository_root(args.root))
        print_report(report, args.json)
        return 0 if report["ok"] else 1

    if args.command == "package":
        root = repository_root(args.root)
        report = health(root)
        report["errors"].extend(check_skill_package(root))
        report["ok"] = not report["errors"]
        print_report(report, args.json)
        return 0 if report["ok"] else 1

    report = select_mode(args.number)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        if report["ok"]:
            print(f"Mode {report['mode']} — {report['label']}")
            print(report["prompt_template"])
        else:
            print(report["error"], file=sys.stderr)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
