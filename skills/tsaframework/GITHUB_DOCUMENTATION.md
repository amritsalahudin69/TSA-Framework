# TSA Prompting Contract

## Purpose

TSA Prompting Contract is an independent AI engineering operating system for request routing, repository context, planning, execution, validation, debugging, knowledge updates, governance, and shutdown.

It is not the TSA Protocol character, film, game, or simulation production system.

## Distribution policy

The current mode is `PRIVATE_INTERNAL_DISTRIBUTION`, with creator-declared
ownership and access limited to the creator and authorized team members.
Private distribution does not require a public `LICENSE` file; it still
requires normal secret, third-party, and unauthorized-content checks.

`PUBLIC_OPEN_SOURCE_DISTRIBUTION` is not authorized. The public
`TSA-Framework` repository is not a release target. A private release may be
published only after a private repository and authorized team access are
verified.

## Architecture

The repository is organized around the AI Contract and runtime:

- `last! AI CONTRACT.md` — 50 governance agreements.
- `runtime/` — mode selection, boot, execution, debugging, knowledge updates, and shutdown.
- `prompt/` — mode-specific prompt templates.
- `# Sprint 0 — TSA Architecture.md` through `# Sprint 9 — Governance & Versioning.md` — architecture and lifecycle specifications.
- `PATCH_MANIFEST.md` — v1.7 runtime and contract patch inventory.
- `examples/` — project-specific prompts retained in the source checkout;
  excluded from the distributable skill ZIP and Git-generated source snapshots.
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

## P0 CLI installation

Python 3.10+ is required. The P0 implementation uses only the standard library.

Development installation:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# POSIX, Linux, or Git Bash
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

pipx installation:

```bash
pipx install .
tsa --help
```

Verify PATH resolution:

```bash
tsa version
tsa doctor
```

To upgrade the source checkout, use an isolated environment:

```bash
python -m pip install --upgrade --force-reinstall .
```

To uninstall with pipx:

```bash
pipx uninstall tsa-engineering-os
```

## P0 commands

```text
tsa --help
tsa version
tsa doctor
tsa init
tsa status
```

Commands support `--json` where structured output is useful. Exit codes are
`0` for success, `1` for operational errors, and `2` for argument or state errors.

## Storage and isolation

`tsa init` creates `.tsa/project.json` at the nearest Git root. Without Git,
the working directory becomes the project root. The state records:

- Schema version
- UUID project identity
- Canonical repository path
- Creation timestamp
- Optional current-session identity
- Task records

Writes use temporary files plus atomic replacement. Repeated init leaves valid
state unchanged. Malformed JSON or unsupported schemas are reported rather than
silently overwritten. P0 provides no global project registry or migration engine.

## Verification

```bash
python -m unittest discover -s tests -v
python tools/tsa_contract_check.py health --root .
python tools/tsa_contract_check.py package --root skills/tsaframework
python -m tsa.cli --help
python -m tsa.cli version
python -m tsa.cli doctor
```

## Troubleshooting

- If `tsa` is not found, verify that the virtual-environment Scripts/bin directory
  or pipx bin directory is in PATH.
- If `status` says the project is not initialized, run `tsa init`.
- If state is malformed, inspect `.tsa/project.json`; P0 does not overwrite it.
- Windows, Git Bash, and WSL environment coverage depends on the host environment.

## P0 limitations and future phases

P0 provides version, doctor, init, status, project identity, local isolated state,
atomic writes, and validation.

- P1: migrations and backups
- P2: session and task lifecycle operations
- P3: validation and handoff automation
- P4: governed knowledge and memory integration

## P1 engineering continuity

P1 adds project-local sessions, persistent tasks, bounded context preparation,
portable handoffs, optimistic revisions, and P0 schema migration.

Session lifecycle:

```bash
tsa session create --id review-a --title "Continuity review"
tsa session list
tsa session show review-a
tsa session resume review-a
tsa session close review-a
```

Task lifecycle:

```bash
tsa task create --id task-a --title "Implement continuity" \
  --goal "Preserve work across sessions" --session review-a \
  --criteria "CLI integration tests pass"
tsa task show task-a
tsa task update task-a --revision 1 --status in_progress \
  --file tsa/cli.py --decision "Reuse P0 project state"
```

Task status transitions reject terminal-state regressions and invalid transitions.
A task update requires both the task revision and the current project revision.
Validation evidence is evidence supplied by the caller; TSA does not infer PASS.

Context:

```bash
tsa context prepare --task task-a --session review-a --mode 3 \
  --changed-file tsa/cli.py
```

Context output is deterministic and bounded. It selects mode-specific sources
and task/session metadata, decisions, changed files, evidence, and blockers.
It does not automatically scan all project files or infer arbitrary dependencies.

Handoff:

```bash
tsa handoff create --task task-a --session review-a --output handoff.json
tsa handoff inspect handoff.json
```

A handoff is a snapshot: it cannot overwrite project state. It identifies the
project, source session/task, goal, status, decisions, files, evidence, blockers,
suggested next action, state revision, and generation timestamp.

Foreign-project handoffs are rejected. If the handoff revision is older than the
current project revision, inspection reports it as stale. Import/mutation of
handoff data is not implemented in P1.

## P1 state revision and migration

P1 uses project state schema v2 with a global optimistic project revision.
Session and task changes increment the project revision. Mutations re-read state
and reject stale revisions before atomic replacement.

P0 schema v1 is migrated on read only when invoked through the CLI. P1 creates
`.tsa/backups/project-v1-<timestamp>.json`, adds P1 collections and revision 1,
preserves the P0 project UUID, and atomically writes schema v2. Unknown future
schemas are rejected without overwrite.

Atomic temporary-file replacement protects interrupted writes, but P1 concurrency
guarantees come from optimistic revision checks rather than atomic replacement alone.

## P1 limitations

- P1 does not store full conversation transcripts.
- P1 does not integrate automatically with external agent hosts.
- P1 does not provide P2 brainstorming, P3 knowledge evolution, or P4 cross-agent frameworks.
- P1 does not infer source-code dependencies or validation PASS status.
- Handoff continuity is process-safe, not proof of real multi-agent host compatibility.

## P2 brainstorm and pre-production

P2 adds project-local brainstorming records, explicit engineering decisions,
adaptive pre-production plans, and safe foundation scaffold previews.

Create and evaluate a brainstorm:

```bash
tsa brainstorm create --id feature-a --title "Feature idea" \
  --problem "Reduce repetitive setup" \
  --goal "Provide a bounded foundation" \
  --constraint "Standard library only" \
  --fact "P0/P1 state is project-local" \
  --assumption "No external database is required" \
  --alternative "JSON state" \
  --risk "Concurrent edits"
tsa brainstorm evaluate feature-a --revision 1 --status EVALUATED \
  --feasibility high --tradeoff "JSON is simple" \
  --selected "JSON state"
tsa brainstorm evaluate feature-a --revision 2 --status APPROVED
```

Supported lifecycle statuses are `DRAFT`, `EVALUATED`, `APPROVED`,
`HANDOFF_READY`, and `REJECTED`. Evaluation is revision-controlled and preserves
history.

Create a project-local approved decision only with explicit authorization:

```bash
tsa brainstorm decide feature-a --revision 3 \
  --owner "project-owner" \
  --reason "JSON state satisfies approved project constraints" \
  --evidence "P0/P1 acceptance suite" \
  --alternative "SQLite" --output PROJECT_BRIEF.md --authorized
```

Python stores the decision and its revision. It does not turn agent ideas into
user approval or rewrite global TSA policies.

Plan and preview:

```bash
tsa project plan --decision <decision-id> --revision 1 \
  --requirement "Offline CLI" --artifact brief --artifact architecture
tsa project scaffold --plan <plan-id> --dry-run
tsa project inspect
```

Scaffolding writes only selected files inside the current project root.
Existing files require `--force-existing` and are never overwritten silently.
Dry-run performs no writes. Repeated generation is state-recorded and conflict-aware.

ERD generation is conditional:

```bash
tsa project plan --decision <decision-id> --revision 1 \
  --requirement "Persist normalized orders" --relational \
  --entity Order --relationship "Order contains Item"
```

Without approved relational entities and relationships, P2 does not generate
`ERD.md`.

## P2 context and handoff integration

```bash
tsa context prepare --mode 3 --brainstorm feature-a \
  --decision <decision-id>
tsa handoff create --task <task-id> --brainstorm feature-a \
  --decision <decision-id> --plan <plan-id> --output handoff.json
```

P2 references are project-local snapshot metadata. Handoff inspection preserves
foreign-project rejection and stale-revision reporting.

## P2 limitations

- Brainstorming content remains project-local and is not promoted to the TSA knowledge registry.
- Candidate generation and engineering tradeoff judgment remain agent responsibilities.
- Python implements lifecycle validation, revision protection, approved plan selection,
  conflict previews, path containment, and artifact writes.
- P2 does not implement P3 knowledge evolution or P4 external-agent integration.

## P3 knowledge evolution

P3 stores project knowledge locally in `.tsa/project.json` and promotes verified
lessons into an independent shared knowledge store.

By default, the shared store is `%USERPROFILE%\.tsa\shared\knowledge.json` on
Windows or `~/.tsa/shared/knowledge.json` on POSIX. Tests may set
`TSA_SHARED_KNOWLEDGE_DIR` to an isolated fixture directory.

Knowledge import is metadata and provenance focused:

```bash
tsa knowledge import --id lesson-atomic --title "Atomic state writes" \
  --category engineering --source "P0/P1 test evidence" \
  --classification PRACTICE --applicability "Python CLI" \
  --evidence "controlled atomic-write test passed" \
  --limitation "Local filesystem only"
```

Lifecycle operations:

```bash
tsa knowledge verify lesson-atomic --revision 1 --status VERIFIED \
  --evidence "fixture validation passed"
tsa knowledge verify lesson-atomic --revision 3 --status ACCEPTED \
  --evidence "cross-project applicability confirmed"
tsa knowledge promote lesson-atomic --revision 5 --authorized
tsa knowledge search "atomic write" --shared
tsa knowledge supersede lesson-atomic --revision 6 --by lesson-atomic-v2
tsa knowledge retire lesson-atomic --revision 7
```

Project knowledge never becomes shared knowledge by import alone. Promotion
requires explicit authorization and verified evidence. Shared records have
independent storage and revision history.

Accepted or promoted knowledge may be reused in a receiving project:

```bash
tsa knowledge reuse lesson-atomic --shared \
  --evidence "Project applicability confirmed"
```

Reuse records preserve the receiving project, knowledge ID, source revision,
sharing scope, and evidence. P3 does not copy or mutate Project A.

## P3 targeted validation

Change-impact preview:

```bash
tsa impact analyze --changed tsa/state.py --criticality high
tsa validate plan --changed tsa/state.py --criticality high
```

Python imports and test-file relationships are observed deterministically.
Markdown and unsupported languages are reported instead of inferred.

Run explicitly trusted commands:

```bash
tsa validate run --changed tsa/state.py \
  --command "python -m unittest discover -s tests -v"
```

P3 permits only allowlisted Python unittest, compileall, and TSA health commands.
It does not execute shell commands extracted from knowledge or imported documents.
A reported PASS means the selected command returned exit code zero.

## P3 limitations

- No vector database or external embedding service.
- No automatic semantic contradiction analysis.
- No arbitrary repository dependency graph.
- No external knowledge synchronization.
- P4 external-agent integration is not implemented.

## P4 agent adapter and distribution

P4 provides a thin standards-compatible adapter over the existing TSA Core.
The adapter does not duplicate project state, knowledge, or validation logic.

```bash
tsa agent discover --json
tsa agent context --task <task-id> --session <session-id> --mode 3 --json
tsa agent handoff --task <task-id> --session <session-id> \
  --output handoff.json --json
tsa mcp manifest --json
tsa release matrix --json
tsa release integrity --root . --json
```

The Copilot CLI staged skill must route operational work to these commands.
The active user-profile skill is not changed by source-repository P4 work.

Distributable wheel, source, and skill assets are private/internal only. Install
them only from the verified private release using an account authorized for
the team. Do not use the public repository or its Releases page.

An MCP-compatible tool manifest is available, but no live MCP server or external
agent orchestration is claimed. Cross-agent acceptance is complete only when a
second accessible host is tested independently.

## Version compatibility

The P4 compatibility matrix reports:

- CLI version
- Core API version
- Project storage schema
- Staged skill version
- Agent adapter version
- Protected contract state

Unknown schema or CLI/Core combinations are rejected rather than silently migrated
or rewritten.

## P4 security and limitations

- Adapter writes remain project-root contained.
- Shared knowledge promotion remains explicitly authorized.
- Arbitrary shell execution is not exposed.
- External agent processes and MCP hosts are not automatically trusted.
- Git Bash and WSL platform results are NOT_TESTED until those hosts are available.
- Publishing, deployment, active skill installation, and live cross-agent host
  configuration require separate authorization.

## P5 live installation and operational acceptance

P5 package version is `1.7.5`. Storage schema remains `4`, Core API `1.0`,
agent adapter `1.0`, and protected contracts remain `LOCKED`.

The supported personal Windows install is an isolated user venv:

```powershell
python -m venv $env:USERPROFILE\.tsa\venv
& "$env:USERPROFILE\.tsa\venv\Scripts\python.exe" -m pip install .\dist\tsa_engineering_os-1.7.5-py3-none-any.whl
[Environment]::SetEnvironmentVariable(
  "Path",
  [Environment]::GetEnvironmentVariable("Path", "User") + ";$env:USERPROFILE\.tsa\venv\Scripts",
  "User"
)
tsa version --json
tsa doctor --json
```

The CLI and skill are installed separately. P5 does not change machine-wide
Python environments or unrelated Copilot skills.

### Copilot skill

Verify discovery without assuming invocation proves behavior:

```powershell
copilot skill list --json
```

The skill is active when the `tsaframework` entry reports
`personal-copilot`, the expected path, and `enabled: true`.

### MCP bridge

The P5 stdio bridge is a real local JSON-RPC process:

```powershell
tsa-mcp
```

It implements initialization, tool discovery, read-only status/context/knowledge/
validation/handoff operations, malformed-request errors, foreign-project checks,
and mutation denial. It is not a general-purpose MCP host or cloud service.

### Upgrade and rollback

Before skill replacement, copy the TSA-specific skill directory to a timestamped
backup. Before CLI replacement, save the current TSA package/version and user
PATH entry.

The baseline P5 path is Windows user venv `$env:USERPROFILE\.tsa\venv`.
Rollback is to remove only this venv and remove only its Scripts directory from
the user PATH, provided no TSA CLI was present before installation. Reinstall
or restore the pre-existing skill from its timestamped backup.

### Platform evidence

- Windows PowerShell: required and tested.
- Git Bash: actual Git Bash is available and the installed Windows TSA executable
  was invoked successfully.
- Ubuntu WSL: an isolated WSL Python 3.12 venv installed the same wheel and ran
  `tsa version` and `tsa doctor`.
- Git Bash's Windows executable alias is not a substitute for WSL; host/platform
  evidence is reported separately.
- A live Copilot host and live Codex host were available. Cross-host handoff was
  tested with a shared disposable Project A. A separate second-agent host is not
  assumed from MCP protocol tests.
