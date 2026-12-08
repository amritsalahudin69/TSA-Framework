# TSA Prompting Contract

## Purpose

TSA Prompting Contract is an independent AI engineering operating system for request routing, repository context, planning, execution, validation, debugging, knowledge updates, governance, and shutdown.

It is not the TSA Protocol character, film, game, or simulation production system.

## Architecture

The repository is organized around the AI Contract and runtime:

- `last! AI CONTRACT.md` — 50 governance agreements.
- `runtime/` — mode selection, boot, execution, debugging, knowledge updates, and shutdown.
- `prompt/` — mode-specific prompt templates.
- `# Sprint 0 — TSA Architecture.md` through `# Sprint 9 — Governance & Versioning.md` — architecture and lifecycle specifications.
- `PATCH_MANIFEST.md` — v1.7 runtime and contract patch inventory.
- `examples/` — project-specific prompt examples, not global contracts.
- `tools/tsa_contract_check.py` — deterministic repository and routing health checks.
- `tests/test_tsa_contract_check.py` — Python standard-library tests.

The 10 Sprints form one chain: architecture defines the system, the operating system defines AI behavior, standards and foundation define project rules and blueprints, real projects and shared knowledge reuse verified repository experience, knowledge evolution adds lessons and reviews, automation provides deterministic tools, memory supplies retrievable context, and governance preserves auditability and versioned change.

## AI Contract and runtime modes

Mode 0 — Direct: quick, non-project answers.

Mode 1 — Micro Patch: a small bug or edit limited to roughly 1–2 files.

Mode 2 — Feature Patch: a bounded feature or integration across a few files.

Mode 3 — Architecture / Foundation: repository architecture, major foundations, or structural changes.

Mode 4 — Review Only: review findings and fixing instructions without implementation.

The authoritative prompt for each mode is mapped in `prompt/PROMPT_SELECTOR.md`. Examples:

```text
Use Mode 0 for: “Explain this function.”
Use Mode 1 for: “Fix this one-line typo.”
Use Mode 2 for: “Add a validated filter to this page.”
Use Mode 3 for: “Design and implement the repository tooling foundation.”
Use Mode 4 for: “Review this diff and list blocking gaps.”
```

## Install

No package installation is required. The Python tooling uses the Python 3 standard library.

From the repository root:

```bash
python3 --version
python3 -m unittest discover -s tests -v
python3 tools/tsa_contract_check.py health
```

The tooling expects to be run from the repository root or receives an explicit root with `--root`.

## Invoke in an AI coding agent

Start with `README_FIRST.md`, then use `runtime/MODE_SELECTOR.md` to select the smallest sufficient mode. Load `runtime/BOOT.md` and only the supporting runtime and target files required by that mode.

For this repository, a Mode 3 request can begin with:

```text
Follow README_FIRST.md and runtime/MODE_SELECTOR.md.
Select Mode 3 — Architecture / Foundation.
Use prompt/MODE_3_FOUNDATION.md and runtime/BOOT.md.
Inspect the repository architecture, implement the smallest justified tooling,
run validation, update only required knowledge documentation, and report gaps.
```

For a small fix, use `prompt/MODE_1_MICRO_PATCH.md` and do not load the full architecture.

## Tooling commands

```bash
# Resolve a prompt template by runtime mode
python3 tools/tsa_contract_check.py mode 3

# Human-readable repository health report
python3 tools/tsa_contract_check.py health

# Machine-readable repository health report
python3 tools/tsa_contract_check.py health --json

# Validate another repository copy
python3 tools/tsa_contract_check.py health --root /path/to/promptingcontract

# Run tests
python3 -m unittest discover -s tests -v
```

The health check validates authoritative files, Sprint 0–9 documents, runtime documents, prompt routing, AI Contract agreement count and numbering, and LOCKED source status markers. It does not infer AI decisions or reason on behalf of an agent.

## Validation

Validation is implemented as a deterministic check:

1. Run the unit tests.
2. Run the health check.
3. Investigate a failing check by root cause.
4. Update affected tooling or documentation only when evidence requires it.
5. Re-run validation.

The runtime debug loop allows at most five debug iterations. This repository does not add an autonomous AI loop.

## Troubleshooting

- **Missing Sprint or runtime file**: restore the authoritative repository path without renaming it.
- **Prompt mapping warning**: compare `prompt/PROMPT_SELECTOR.md` with `prompt/MODE_<n>_<NAME>.md`.
- **Contract agreement count failure**: do not remove agreements to suppress validation; diagnose the source document or merge conflict.
- **LOCKED source warning**: preserve LOCKED documents unless a separately authorized change is in scope.
- **Tests import failure**: run commands from the repository root or set the current directory correctly.

## Governance and maintenance

Preserve `README_FIRST.md`, agent/runtime contracts, prompt templates, the AI Contract, Sprint documents, and `PATCH_MANIFEST.md` unless a separate authorized change is made. Maintain Sprint 0–9 relationships and the one-source responsibility in `last! AI CONTRACT.md`. Store bugs in the pipeline debug log, architecture in the architecture document, decisions in the decision log, current state in the current-state document, and timeline data in the timeline document.

New tooling should be deterministic, stdlib-only when possible, independently testable, and limited to an established lifecycle responsibility. Do not add visual-production, character, film, game, or simulation capabilities.

## Supported capabilities and limitations

Supported:

- Runtime mode resolution
- Prompt-template presence and mapping checks
- Repository integrity checks
- AI Contract structure checks
- Sprint 0–9 presence checks
- Standard-library unit tests
- Machine-readable health output

Not supported:

- Automatic AI reasoning or code generation
- Memory search or an agent database
- Runtime state synchronization
- Automatic knowledge extraction
- CI workflow management
- TSA Protocol visual-production workflows
