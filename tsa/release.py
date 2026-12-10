from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Iterable

from . import __version__


PROTECTED_ROOT_FILES = (
    "README_FIRST.md",
    "README for agent.md",
    "last! AI CONTRACT.md",
    "PATCH_MANIFEST.md",
)

PROTECTED_RUNTIME_FILES = (
    "runtime/MODE_SELECTOR.md",
    "runtime/BOOT.md",
    "runtime/EXECUTION.md",
    "runtime/DEBUG_LOOP.md",
    "runtime/KNOWLEDGE_UPDATE.md",
    "runtime/SHUTDOWN.md",
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compatibility_matrix() -> dict[str, object]:
    return {
        "cli": __version__,
        "core_api": "1.0",
        "storage_schema": 4,
        "skill": "1.7.5",
        "adapter": "1.0",
        "protected_contracts": "LOCKED",
    }


def staged_integrity(root: Path) -> dict[str, object]:
    hashes = {}
    missing = []
    for relative in PROTECTED_ROOT_FILES + PROTECTED_RUNTIME_FILES:
        path = root / relative
        if not path.is_file():
            missing.append(relative)
        else:
            hashes[relative] = sha256_file(path)
    return {"ok": not missing, "missing": missing, "sha256": hashes}
