from __future__ import annotations

import ast
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterable


class ValidationError(Exception):
    pass


def changed_file_dependencies(root: Path, changed_files: Iterable[str]) -> dict[str, Any]:
    direct = []
    inferred = []
    unknown = []
    for name in changed_files:
        path = (root / name).resolve()
        if root.resolve() not in path.parents and path != root.resolve():
            unknown.append({"file": name, "reason": "outside project root"})
            continue
        if not path.is_file():
            unknown.append({"file": name, "reason": "file missing"})
            continue
        if path.suffix == ".py":
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            except (SyntaxError, UnicodeDecodeError) as exc:
                unknown.append({"file": name, "reason": f"cannot analyze Python: {exc}"})
                continue
            imports = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports.extend(alias.name for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imports.append(node.module)
            direct.append({"file": name, "python_imports": sorted(set(imports)), "evidence": "observed"})
        else:
            unknown.append({"file": name, "reason": "dependency analysis unsupported"})
    return {"direct": direct, "declared": [], "inferred": inferred, "unknown": unknown}


def select_tests(root: Path, changed_files: Iterable[str]) -> dict[str, Any]:
    selected = []
    excluded = []
    for name in changed_files:
        path = (root / name).resolve()
        if not path.is_file():
            continue
        if path.name.startswith("test_") and path.suffix == ".py":
            selected.append(str(path.relative_to(root)))
        elif path.suffix == ".py":
            candidate = root / "tests" / ("test_" + path.name)
            if candidate.is_file():
                selected.append(candidate.relative_to(root).as_posix())
            if path.name in {"state.py", "cli.py"}:
                selected.append("tests/test_tsa_cli.py")
        elif path.suffix in {".toml", ".md"}:
            excluded.append(str(path.relative_to(root)))
    selected = sorted(set(selected))
    if not selected:
        excluded.extend([name for name in changed_files if name not in excluded])
    return {
        "selected": selected,
        "excluded": excluded,
        "remaining_risk": "Unknown impact" if not selected else "Targeted only; shared interface and regression risk remains",
    }


def plan_validation(root: Path, changed_files: Iterable[str], criticality: str = "normal") -> dict[str, Any]:
    deps = changed_file_dependencies(root, changed_files)
    tests = select_tests(root, changed_files)
    expanded = bool(
        any(item["file"].replace("\\", "/") in {"tsa/state.py", "tsa/cli.py", "pyproject.toml"}
            for item in deps["direct"])
    )
    if expanded:
        tests["selected"] = ["tests/test_tsa_cli.py", "tests/test_tsa_contract_check.py"]
        tests["remaining_risk"] = "Shared CLI/state surface; full P0-P3 compatibility suite selected"
    return {
        "status": "PARTIAL" if deps["unknown"] and not tests["selected"] else "PASS",
        "message": (
            "Validation plan prepared"
            if not (deps["unknown"] and not tests["selected"])
            else "Validation plan has unknown impact; review required"
        ),
        "changed_files": list(changed_files),
        "dependencies": deps,
        "selected_tests": tests["selected"],
        "excluded": tests["excluded"],
        "criticality": criticality,
        "broader_testing_required": expanded or bool(deps["unknown"]),
        "remaining_risk": tests["remaining_risk"],
        "explanation": (
            "Selected local test modules from changed Python surfaces; "
            "shared CLI/state changes expand to compatibility tests."
        ),
    }


TRUSTED_COMMANDS = {
    "python -m unittest": True,
    "python -m compileall": True,
    "python tools/tsa_contract_check.py": True,
}


def trusted_command(argv: list[str]) -> bool:
    if not argv:
        return False
    executable = Path(argv[0]).name.lower()
    if executable in {"python.exe", "python3", "python"}:
        executable = "python"
    text_parts = [executable] + argv[1:]
    text = " ".join(text_parts)
    if executable not in {"python", "python.exe", "python3", "py"}:
        return False
    for prefix in TRUSTED_COMMANDS:
        if text.startswith(prefix):
            return True
    return False


def run_validation(root: Path, argv: list[str]) -> dict[str, Any]:
    if not trusted_command(argv):
        raise ValidationError("test command is not in the TSA trusted allowlist")
    result = subprocess.run(
        argv,
        cwd=str(root),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    return {
        "status": "PASS" if result.returncode == 0 else "FAIL",
        "exit_code": result.returncode,
        "command": argv,
        "output": result.stdout,
        "working_directory": str(root),
    }
