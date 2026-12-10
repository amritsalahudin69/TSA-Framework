# TSA Framework

TSA (Technical System Architecture) is a general-purpose engineering operating
system for human and AI-assisted software work. It helps keep tasks bounded,
preserve project context, record decisions, validate changes, and govern
reusable engineering knowledge. TSA is not a film, game, character, or
simulation production framework.

- **Version:** 1.7.5 (CLI/Core and staged skill)
- **Project state schema:** 4
- **Agent adapter protocol:** 1.0
- **Distribution:** `PRIVATE_INTERNAL_DISTRIBUTION`
- **Ownership:** Creator-declared
- **Status:** LOCKED TSA contracts; private release publication is pending required gates.

> **Release notice:** No private 1.7.5 release is published. The public
> `TSA-Framework` repository is not an authorized distribution target. Do not
> download or publish internal TSA artifacts there.

## Distribution policy

The creator has designated TSA for private/internal use by the creator and
authorized team members only. No public/open-source distribution or public
license is requested. Private distribution does not require a public `LICENSE`
file; it still requires authorized access and normal checks for secrets,
third-party material, and unrelated or unauthorized content.

Distribution modes are distinct:

- `PRIVATE_INTERNAL_DISTRIBUTION` is the current, authorized mode. Artifacts
  may be shared only through a verified private repository with authorized
  team access.
- `PUBLIC_OPEN_SOURCE_DISTRIBUTION` is not authorized. Do not use the public
  repository or publish public assets unless the creator gives a new,
  explicit instruction and all applicable rights and security gates pass.

## Why TSA

AI-assisted engineering can lose context, reload irrelevant material, repeat
decisions, broaden scope, or claim validation without evidence. TSA supplies
small, traceable mechanisms to address those problems while keeping engineering
judgment with the engineer and agent.

Its operating principle is **Read Less, Think More**: select the lightest mode
that meets the task, load only relevant context, and stop after acceptance.
Prefer **REUSE -> EXTEND -> BUILD**. TSA is a governance and context framework,
not an autonomous reasoning engine.

The system has four related parts:

- **TSA contracts and skill**: authoritative AI Agreements, Sprints 0-9,
  runtime documents, mode prompts, and source-routing map.
- **TSA Core/CLI**: a Python package for project-local identity, sessions,
  tasks, context, decisions, pre-production, knowledge, and targeted validation.
- **Agent adapter and MCP bridge**: a JSON adapter plus the `tsa-mcp` stdio
  process. Host discovery/configuration remains the host's responsibility.
- **Knowledge storage**: project knowledge stays inside the project; explicitly
  promoted shared knowledge is kept separately in the user's home directory.

The installed agent skill explains how to follow the contracts. The CLI
implements bounded data and filesystem operations. Neither replaces agent
judgment or user authorization.

## Implemented capabilities

| Area | Implemented behavior | Boundary |
|---|---|---|
| Project identity | `tsa init` creates `.tsa/project.json`; projects have separate UUIDs and state. | No global project registry or cloud sync. |
| Sessions and tasks | Persistent lifecycle, revisions, acceptance criteria, decisions, changed files, blockers, and validation evidence. | No conversation transcript capture. |
| Context and handoff | Bounded mode/task/session context; portable, inspectable handoff snapshots. | Handoffs are read-only snapshots, not automatic state imports. |
| Brainstorm and decisions | Project-local alternatives, assumptions, risks, lifecycle, revision-controlled decisions, explicit authorization. | Python stores the record; it does not decide or approve for a user. |
| Pre-production | Adaptive plans and dry-run/conflict-aware project scaffolding. | Writes are project-root-contained; existing files require explicit `--force-existing`. |
| Conditional ERD | An ERD artifact is considered only when a relational plan includes entities and relationships. | No database is created or migrated. |
| Knowledge | Provenance, evidence class, verification, lifecycle, bounded search, sharing, and receiving-project reuse records. | Search is deterministic metadata/text matching, not semantic reasoning. |
| Impact and validation | Python import observations, local-test selection, validation plans, and allowlisted command execution. | Not a universal dependency graph; caller-supplied evidence is not inferred. |
| Agent integration | Discovery/context/handoff adapter, staged Copilot skill, MCP-compatible stdio tools. | Host integration must be configured and tested separately. |
| Governance | Compatibility information, source health checks, package checks, and protected-contract inventory. | Health checks do not prove all operating-system behavior or legal rights. |

### Operating lifecycle and modes

The skill routes work through:

```text
REQUEST -> MODE -> CONTEXT -> SPRINT REQUIREMENTS -> DECISION -> EXECUTION
        -> VALIDATION -> DEBUG POLICY -> KNOWLEDGE UPDATE -> GOVERNANCE -> STOP
```

| Mode | Purpose | Prompt |
|---|---|---|
| 0 | Quick answer or non-project request | `prompt/MODE_0_DIRECT.md` |
| 1 | Small patch, usually one or two files | `prompt/MODE_1_MICRO_PATCH.md` |
| 2 | Bounded feature or integration | `prompt/MODE_2_FEATURE_PATCH.md` |
| 3 | Architecture, foundation, or broad structural change | `prompt/MODE_3_FOUNDATION.md` |
| 4 | Review or audit without implementation | `prompt/MODE_4_REVIEW.md` |

Use `prompt/PROMPT_SELECTOR.md` and `runtime/MODE_SELECTOR.md`. The 50
agreements in `last! AI CONTRACT.md` and the Sprint 0-9 source documents remain
authoritative. The runtime debug policy is bounded to five iterations.

## Quick start

Install the 1.7.5 wheel into an isolated environment using the platform-specific
instructions below, activate that environment, then run:

```text
tsa --help
tsa version
tsa doctor
```

In a new or existing Git project:

```text
tsa init
tsa status
tsa session create --id session-1 --title "First engineering session"
tsa task create --id task-1 --title "Add a project capability" --goal "Deliver the agreed change" --session session-1 --criteria "Project tests pass"
tsa context prepare --task task-1 --session session-1 --mode 2
```

Brainstorm and approve before production work:

```text
tsa brainstorm create --id idea-1 --title "Project capability" --problem "Describe the user problem" --goal "Describe the outcome" --constraint "Keep the change bounded" --alternative "Option A"
tsa brainstorm evaluate idea-1 --revision 1 --status EVALUATED --feasibility high --selected "Option A"
tsa brainstorm evaluate idea-1 --revision 2 --status APPROVED
tsa brainstorm decide idea-1 --revision 3 --owner "project-owner" --reason "The selected option meets the recorded constraints" --evidence "Review the evidence here" --authorized
tsa project plan --decision DECISION_ID --revision 1 --requirement "Deliver the capability" --artifact brief
tsa project scaffold --plan PLAN_ID --dry-run
```

Replace `DECISION_ID` and `PLAN_ID` with the IDs returned by the preceding
commands. Inspect the dry-run output; omit `--dry-run` only when authorized to
write the listed files. Use `--force-existing` only after deciding to replace
conflicting files.

Analyze and run project validation using a command from TSA's allowlist:

```text
tsa impact analyze --changed src/example.py
tsa validate plan --changed src/example.py
tsa validate run --changed src/example.py --command "python -m unittest discover -s tests -v"
```

The example test command assumes the project uses Python `unittest` and has a
`tests` directory. Do not report a passing run as meaningful if that is not the
project's real test suite. Arbitrary shell commands are rejected.

Create and inspect a handoff, then continue the task in another session:

```text
tsa handoff create --task task-1 --session session-1 --output handoff.json
tsa handoff inspect handoff.json
tsa session create --id session-2 --title "Continue task"
tsa task update task-1 --revision 1 --session session-2
tsa context prepare --task task-1 --session session-2 --mode 2
```

The handoff remains a snapshot; it is not imported automatically. Review it,
then use the existing project task/session records. `task update` requires the
current task revision; read it with `tsa task show task-1` if the task was
updated earlier.

## Installation

### Requirements and release availability

- Python 3.10 or newer.
- The runtime package uses only the Python standard library.
- Install the wheel from a trusted source and verify its SHA256 against the
  release checksum manifest before use.
- **There is not yet a published private TSA 1.7.5 GitHub Release.** No
  private release repository has been verified, so no authorized download
  location is available yet.
- Distribution is limited to the creator and authorized team members. Do not
  mirror, redistribute, or install assets obtained from an unverified public
  location.

After the owner provides access to the verified private repository, download
`tsa_engineering_os-1.7.5-py3-none-any.whl` and `SHA256SUMS.txt` from its
private Releases page. Verify the checksum before installation. Installing a
wheel requires no project runtime dependencies and does not require
administrator/root access.

The concise release-asset instructions are in
[`docs/INSTALLATION_1.7.5.md`](docs/INSTALLATION_1.7.5.md).

### Windows PowerShell

Install Python 3.10+ for the current user. The Python Launcher is convenient;
if unavailable, use the installed `python` executable.

```powershell
py -3.10 --version
py -3.10 -m venv "$HOME\.tsa\venv"
& "$HOME\.tsa\venv\Scripts\python.exe" -m pip install --upgrade pip
& "$HOME\.tsa\venv\Scripts\python.exe" -m pip install .\tsa_engineering_os-1.7.5-py3-none-any.whl
& "$HOME\.tsa\venv\Scripts\tsa.exe" --help
& "$HOME\.tsa\venv\Scripts\tsa.exe" version
```

To use `tsa` without the full path in a terminal, activate the environment:

```powershell
& "$HOME\.tsa\venv\Scripts\Activate.ps1"
tsa doctor
```

If PowerShell's execution policy prevents activating the script, do not weaken
the machine-wide policy; invoke the executable by its full path instead.

### Windows Git Bash

Git Bash uses Windows Python and the Windows venv layout. It is not a Linux
installation.

```bash
python --version
python -m venv "$HOME/.tsa/venv"
source "$HOME/.tsa/venv/Scripts/activate"
python -m pip install --upgrade pip
python -m pip install ./tsa_engineering_os-1.7.5-py3-none-any.whl
tsa.exe --help
tsa.exe version
```

### Ubuntu on WSL

Install Python inside Ubuntu; Windows Python is not a substitute. Ubuntu 24.04
normally provides Python 3.12. The commands below use the WSL home directory,
not a Windows venv.

```bash
python3 --version
python3 -m venv "$HOME/.tsa/venv"
. "$HOME/.tsa/venv/bin/activate"
python -m pip install --upgrade pip
python -m pip install /path/to/tsa_engineering_os-1.7.5-py3-none-any.whl
tsa --help
tsa version
```

If the wheel is on the Windows filesystem, use its WSL-mounted path, such as
`/mnt/c/Users/your-name/Downloads/tsa_engineering_os-1.7.5-py3-none-any.whl`.

### Native Linux

Use the distribution's user-level Python and venv support; do not install TSA
into the system interpreter. On Debian/Ubuntu, if `venv` is missing, install
the distribution's `python3-venv` package through the administrator responsible
for that machine.

```bash
python3 --version
python3 -m venv "$HOME/.tsa/venv"
. "$HOME/.tsa/venv/bin/activate"
python -m pip install --upgrade pip
python -m pip install /path/to/tsa_engineering_os-1.7.5-py3-none-any.whl
tsa --help
tsa version
```

### macOS

Use a supported Python 3.10+ installation (for example, the official Python
installer or a user-managed package manager). Do not use the system Python for
the TSA environment.

```bash
python3 --version
python3 -m venv "$HOME/.tsa/venv"
. "$HOME/.tsa/venv/bin/activate"
python -m pip install --upgrade pip
python -m pip install /path/to/tsa_engineering_os-1.7.5-py3-none-any.whl
tsa --help
tsa version
```

### Install from source or with pipx

For development from a source checkout, install in a virtual environment:

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Git Bash: source .venv/Scripts/activate
# Linux, WSL, macOS: source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install .
```

Source builds use the isolated build backend declared in `pyproject.toml`
(`setuptools>=68`); the build frontend may need network access to obtain build
requirements. `pipx` is an optional way to isolate a published CLI app when
available:

```bash
pipx install ./tsa_engineering_os-1.7.5-py3-none-any.whl
```

Otherwise the `venv` workflow is the supported fallback.

Do not install from an unverified checkout or download a wheel from an
unofficial mirror.

## Dependencies and offline use

| Dependency | Required? | Purpose |
|---|---|---|
| Python >=3.10 | Yes | Runtime. |
| Python standard library | Yes | CLI, JSON state, filesystem operations, subprocess validation, and MCP stdio bridge. |
| `setuptools>=68` | Build only | PEP 517 build backend for source and wheel creation. |
| `build` | Maintainer build tool | Creates wheel and source distribution; not a runtime dependency. |
| MCP host | Optional | Required only when connecting `tsa-mcp` to an MCP-capable host. |
| Copilot CLI or another agent host | Optional | Used for skill/agent workflows; TSA CLI works independently. |

A downloaded wheel can be installed offline with `python -m pip install
--no-deps <wheel>` if the matching Python interpreter is already installed.
Source installation/build may need build dependencies from the package index
unless they are cached. No network service is required by TSA at runtime.

Diagnose installation issues with `python --version`, `python -m pip --version`,
`python -m pip show tsa-engineering-os`, `tsa version`, and `tsa doctor`.
`tsa doctor` checks Python, package importability, Git-root detection, and the
project state when one is present. A missing project state is informational;
run `tsa init` to create one.

## Complete CLI reference

Global help:

```text
tsa --help
tsa <group> --help
tsa <group> <command> --help
```

`--json` is available on each leaf command to emit structured JSON. The top
level also accepts `tsa --json <command> ...`. Paths are interpreted by the
current operating system and relative paths are resolved from the current
working directory.

### Project, session, task, and context commands

| Command | Exact syntax and options | Input/output, prerequisites, and example |
|---|---|---|
| `version` | `tsa version [--json]` | Prints the installed CLI version. Example: `tsa version`. |
| `doctor` | `tsa doctor [--json]` | Checks local Python/package/Git/project-state health; exit code is nonzero for invalid project state or missing package. Example: `tsa doctor --json`. |
| `init` | `tsa init [--json]` | Creates project state at the nearest Git root, or current directory without Git. Safe to repeat; malformed state is not overwritten. Example: `tsa init`. |
| `status` | `tsa status [--json]` | Requires an initialized project; reports project UUID, schema, revision, and record counts. Example: `tsa status`. |
| `session create` | `tsa session create [--id ID] [--title TITLE] [--json]` | Requires `tsa init`; returns a new session and makes it current. ID defaults to a UUID; title defaults to `Engineering session`. Duplicate IDs fail. Example: `tsa session create --id sprint-1 --title "Sprint work"`. |
| `session list` | `tsa session list [--json]` | Lists sessions in the current project. Example: `tsa session list`. |
| `session show` | `tsa session show SESSION_ID [--json]` | Requires an existing session; unknown ID fails. Example: `tsa session show sprint-1`. |
| `session resume` | `tsa session resume SESSION_ID [--json]` | Reopens an existing session and makes it current; unknown ID fails. Example: `tsa session resume sprint-1`. |
| `session close` | `tsa session close SESSION_ID [--json]` | Closes an existing session. Example: `tsa session close sprint-1`. |
| `task create` | `tsa task create [--id ID] --title TITLE --goal GOAL [--session SESSION] [--criteria CRITERIA ...] [--json]` | Requires an initialized project; optional session must exist. `--criteria` may be repeated. Example: `tsa task create --title "Add tests" --goal "Cover new behavior" --session sprint-1 --criteria "Tests pass"`. |
| `task show` | `tsa task show TASK_ID [--json]` | Requires an existing task. Example: `tsa task show task-1`. |
| `task update` | `tsa task update TASK_ID --revision N [--status {backlog,blocked,cancelled,done,in_progress,todo}] [--title TITLE] [--goal GOAL] [--session SESSION] [--criteria CRITERIA ...] [--file FILE ...] [--decision DECISION ...] [--blocker BLOCKER ...] [--validation EVIDENCE ...] [--json]` | Requires the current task revision; stale revisions and invalid status transitions fail. Repeat `--file`, `--decision`, `--blocker`, or `--validation` to append evidence. Example: `tsa task update task-1 --revision 1 --status in_progress --file src/app.py`. |
| `context prepare` | `tsa context prepare [--task TASK] [--session SESSION] [--mode {0,1,2,3,4}] [--changed-file FILE ...] [--brainstorm ID] [--decision ID] [--knowledge ID ...] [--json]` | Requires an initialized project; supplied references must exist and knowledge must be reusable. Returns bounded metadata and relevant source paths, not full source content. Example: `tsa context prepare --task task-1 --session sprint-1 --mode 2 --changed-file src/app.py`. |
| `handoff create` | `tsa handoff create --task TASK [--session SESSION] --output FILE [--brainstorm ID] [--decision ID] [--plan ID] [--knowledge ID ...] [--json]` | Requires an existing task; optional references must exist. Writes an atomic portable snapshot at `FILE`. Example: `tsa handoff create --task task-1 --session sprint-1 --output handoff.json`. |
| `handoff inspect` | `tsa handoff inspect HANDOFF_FILE [--json]` | Reads a snapshot and reports foreign-project or stale state; does not import or mutate it. Example: `tsa handoff inspect handoff.json`. |

### Brainstorm and pre-production commands

| Command | Exact syntax and options | Input/output, prerequisites, and example |
|---|---|---|
| `brainstorm create` | `tsa brainstorm create [--id ID] --title TITLE --problem PROBLEM [--goal TEXT ...] [--constraint TEXT ...] [--fact TEXT ...] [--assumption TEXT ...] [--alternative TEXT ...] [--risk TEXT ...] [--json]` | Creates a project-local draft. Repeat list options to add multiple items. Example: `tsa brainstorm create --id idea-1 --title "Search" --problem "Find records" --goal "Bound query cost" --alternative "Metadata search"`. |
| `brainstorm list` | `tsa brainstorm list [--json]` | Lists project-local brainstorms. Example: `tsa brainstorm list`. |
| `brainstorm show` | `tsa brainstorm show BRAINSTORM_ID [--json]` | Shows one brainstorm and revision. Example: `tsa brainstorm show idea-1`. |
| `brainstorm evaluate` | `tsa brainstorm evaluate BRAINSTORM_ID --revision N --status {DRAFT,EVALUATED,APPROVED,HANDOFF_READY,REJECTED} [--feasibility TEXT] [--tradeoff TEXT ...] [--risk TEXT ...] [--alternative TEXT ...] [--selected TEXT] [--json]` | Requires current brainstorm revision; records evaluation and lifecycle history. Example: `tsa brainstorm evaluate idea-1 --revision 1 --status EVALUATED --selected "Metadata search"`. |
| `brainstorm decide` | `tsa brainstorm decide BRAINSTORM_ID --revision N --owner OWNER --reason TEXT [--evidence TEXT ...] [--alternative TEXT ...] [--output TEXT ...] [--authorized] [--json]` | Requires the current revision and explicit `--authorized` to create an approved decision. TSA cannot provide the user's authorization. Example: `tsa brainstorm decide idea-1 --revision 2 --owner "maintainer" --reason "Fits constraints" --authorized`. |
| `project plan` | `tsa project plan --decision ID --revision N [--requirement TEXT ...] [--assumption TEXT ...] [--blocker TEXT ...] [--artifact KEY ...] [--relational] [--entity NAME ...] [--relationship TEXT ...] [--knowledge ID ...] [--json]` | Requires a valid decision and current revision. Chooses an adaptive list of supported artifacts. ERD is conditional on a relational plan with entities and relationships. Example: `tsa project plan --decision DECISION_ID --revision 1 --requirement "Record orders" --artifact brief`. |
| `project scaffold` | `tsa project scaffold --plan ID [--dry-run] [--force-existing] [--json]` | Requires an approved, authorized decision behind the plan. Dry-run previews only. Existing files produce conflicts unless `--force-existing` is explicitly supplied; inspect and back up before allowing replacement. Example: `tsa project scaffold --plan PLAN_ID --dry-run`. |
| `project inspect` | `tsa project inspect [--json]` | Requires an initialized project; reports plan and generated-artifact records. Example: `tsa project inspect`. |

### Knowledge commands

Knowledge is project-local by default. Shared records are separate and become
reusable only through the governed lifecycle.

| Command | Exact syntax and options | Input/output, prerequisites, and example |
|---|---|---|
| `knowledge import` | `tsa knowledge import --id ID --title TITLE --category CATEGORY --source SOURCE [--source-version VERSION] [--document FILE] [--classification {FACT,INFERENCE,HYPOTHESIS,PRACTICE}] [--applicability TEXT ...] [--exclusion TEXT ...] [--dependency TEXT ...] [--assumption TEXT ...] [--evidence TEXT ...] [--limitation TEXT ...] [--scope {PROJECT,SHARED}] [--authorized] [--json]` | Imports metadata into the project store. Optional `--document` must exist; shared import is not created by this command even with `--authorized` (verify then promote). Duplicate IDs fail. Example: `tsa knowledge import --id lesson-1 --title "Atomic writes" --category engineering --source "Test evidence" --classification PRACTICE --evidence "Test passed"`. |
| `knowledge list` | `tsa knowledge list [--shared] [--json]` | Lists project records or the separate shared store. Example: `tsa knowledge list --shared`. |
| `knowledge show` | `tsa knowledge show KNOWLEDGE_ID [--shared] [--json]` | Shows a record from the selected store. Example: `tsa knowledge show lesson-1`. |
| `knowledge verify` | `tsa knowledge verify KNOWLEDGE_ID --revision N --evidence TEXT [--evidence TEXT ...] [--status {VERIFIED,TRIAL,ACCEPTED}] [--shared] [--json]` | Requires current record revision and evidence; invalid lifecycle transitions fail. Example: `tsa knowledge verify lesson-1 --revision 1 --evidence "Reproduced test passed"`. |
| `knowledge promote` | `tsa knowledge promote KNOWLEDGE_ID --revision N [--authorized] [--scope {SHARED}] [--json]` | Requires accepted, evidence-backed knowledge, current revision, and explicit authorization. Example: `tsa knowledge promote lesson-1 --revision 5 --authorized`. |
| `knowledge supersede` | `tsa knowledge supersede KNOWLEDGE_ID --revision N --by NEW_ID [--json]` | Requires current revision and an existing successor record. Example: `tsa knowledge supersede lesson-1 --revision 6 --by lesson-2`. |
| `knowledge retire` | `tsa knowledge retire KNOWLEDGE_ID --revision N [--json]` | Requires current revision; retired knowledge is excluded from search. Example: `tsa knowledge retire lesson-1 --revision 7`. |
| `knowledge search` | `tsa knowledge search QUERY [--limit N] [--shared] [--json]` | Searches project records or `--shared` metadata/text fields; limit defaults to 10. This is not semantic/vector search. Example: `tsa knowledge search "atomic writes" --shared`. |
| `knowledge reuse` | `tsa knowledge reuse KNOWLEDGE_ID [--shared] [--evidence TEXT ...] [--json]` | Requires a reusable record; records receiving-project provenance/evidence rather than copying or mutating the source project. Example: `tsa knowledge reuse lesson-1 --shared --evidence "Applicable to this project"`. |

The shared store defaults to `~/.tsa/shared/knowledge.json` (Windows resolves
`~` to the current user's home directory). `TSA_SHARED_KNOWLEDGE_DIR` may point
to a different directory. Back up the shared store separately from project
`.tsa/` data.

### Impact, validation, agent, MCP, and release commands

| Command | Exact syntax and options | Input/output, prerequisites, and example |
|---|---|---|
| `impact analyze` | `tsa impact analyze --changed FILE [--changed FILE ...] [--criticality {low,normal,high,critical}] [--json]` | Requires an initialized project. Reports observed Python imports, selected local tests, unknown impact, and remaining risk. Example: `tsa impact analyze --changed tsa/state.py --criticality high`. |
| `validate plan` | `tsa validate plan --changed FILE [--changed FILE ...] [--criticality {low,normal,high,critical}] [--json]` | Requires an initialized project. Returns a targeted plan; unsupported file types and unknown impact are surfaced. Example: `tsa validate plan --changed README.md`. |
| `validate run` | `tsa validate run [--changed FILE ...] --command COMMAND [--command COMMAND ...] [--json]` | Requires an initialized project; every command must match TSA's allowlist (`python -m unittest`, `python -m compileall`, or `python tools/tsa_contract_check.py`). Exit status reflects the command process. Arbitrary shell/cleanup commands fail closed. Example: `tsa validate run --changed tsa/state.py --command "python -m unittest discover -s tests -v"`. |
| `agent discover` | `tsa agent discover [--json]` | Reports adapter and current project discovery data. Example: `tsa agent discover --json`. |
| `agent context` | `tsa agent context [--task TASK] [--session SESSION] [--mode {0,1,2,3,4}] [--knowledge ID ...] [--json]` | Requires an initialized project; returns bounded context metadata for an agent adapter. Example: `tsa agent context --task task-1 --mode 2 --json`. |
| `agent handoff` | `tsa agent handoff --task TASK [--session SESSION] --output FILE [--json]` | Requires an existing task; creates the same portable snapshot as `handoff create`. Example: `tsa agent handoff --task task-1 --output handoff.json`. |
| `mcp manifest` | `tsa mcp manifest [--json]` | Lists only the bounded read-only tools supported by the stdio bridge. It does not configure an MCP host. Example: `tsa mcp manifest --json`. |
| `release matrix` | `tsa release matrix [--json]` | Reports CLI/Core, storage, skill, adapter, and protected-contract compatibility metadata. Example: `tsa release matrix --json`. |
| `release integrity` | `tsa release integrity [--root PATH] [--json]` | Verifies that required protected source files exist and reports their SHA256 values; it does not compare them with a remote or historical checksum database. Example: `tsa release integrity --root . --json`. |
| `tsa-mcp` executable | `tsa-mcp` | Starts a line-oriented JSON-RPC process on stdin/stdout. Supports initialization, tool discovery/calls, and ping. It is not a host application or network server. Configure only in an MCP host whose transport and security settings you have verified. |

Useful exit-code semantics: successful operations return zero; operational or
state conflicts return nonzero; parser/argument errors are reported by
`argparse`. Prefer `--json` when a caller must consume output.

## Agent and MCP integration

### GitHub Copilot CLI

The staged skill package is `skills/tsaframework/`. Install it only in the
Copilot CLI skill directory for the user who should receive it; the previously
verified Windows user location is
`%USERPROFILE%\.copilot\skills\tsaframework`. Back up an existing
`tsaframework` directory before replacement and do not overwrite other skills.
Start a fresh Copilot CLI process, then verify discovery with:

```text
copilot skill list --json
```

Discovery only proves that Copilot can see a skill. Separately test a harmless
invocation and confirm it follows the expected TSA routing. Skill reload and
discovery details may vary by Copilot CLI version.

### Codex and other agents

TSA CLI commands are agent-independent. Use `tsa agent discover`, `tsa agent
context`, and `tsa agent handoff` from a host integration that you explicitly
configure. Skill directory conventions are host- and version-specific; install
the skill only in a directory documented by that installed host and verify
discovery there. Do not copy it into Copilot's directory and assume another
agent will discover it. A human-reviewed handoff can also be inspected with
`tsa handoff inspect`.

### MCP bridge

The `tsa-mcp` executable implements a local stdio JSON-RPC bridge with a
read-only tool set: status, bounded context, knowledge search, validation plan,
and handoff inspection. It rejects mutation tools. The bridge's existence and
protocol smoke test do not prove that a particular MCP host is configured,
trusted, or compatible. Follow that host's documented stdio configuration,
use an explicit executable path where appropriate, and verify tool discovery
and a read-only call before use. Do not expose the process as a network service.

## Maintenance, data, and security

### Data locations and backup

- Project state: `<project>/.tsa/project.json`; older schemas are backed up
  under `.tsa/backups/` when migrated.
- Shared knowledge: `~/.tsa/shared/knowledge.json`, or the location selected
  by `TSA_SHARED_KNOWLEDGE_DIR`.
- Handoff snapshots: written to the explicit path supplied to `--output`.
- CLI and skill: the virtual environment and agent-specific directories chosen
  by the installer.

Back up project `.tsa` directories, handoff files, shared knowledge, and any
agent skill installation independently. These are plain JSON/text files;
protect them with the same filesystem access controls as project source.
Project isolation is local filesystem isolation, not encryption or access
control between OS accounts.

### Upgrade, rollback, and uninstall

The safest upgrade is to create a fresh versioned venv, install and verify the
wheel there, then switch the user's invocation to that environment. Preserve
the prior venv and skill directory until acceptance. Do not replace personal
skills silently.

For rollback, reactivate the previous venv and restore only the TSA skill
directory from its backup. TSA project data is separate from the installed
package; uninstalling the CLI does not remove `.tsa` project data or the shared
knowledge store. To uninstall a venv-based CLI, remove only the explicitly
created TSA venv after confirming it contains no unrelated packages. To
uninstall a pipx-managed CLI, use `pipx uninstall tsa-engineering-os`. Remove
project data only as a separate, deliberate action after backing it up.

### Troubleshooting and security boundaries

- `tsa` not found: activate the intended venv or call its `Scripts`/`bin`
  executable directly; confirm `python -m pip show tsa-engineering-os`.
- `project not initialized`: run `tsa init` from the intended project.
- Malformed/unsupported state: back up and inspect `.tsa/project.json`; TSA
  reports errors rather than silently replacing unknown state.
- Revision conflict: inspect current session/task/knowledge revision and retry
  only after reconciling changes.
- Scaffold conflict: inspect `project scaffold --dry-run`; do not authorize
  overwriting existing files without a backup and explicit decision.
- Shared knowledge write denied: verify the evidence and authorization
  requirements; do not bypass the lifecycle.
- MCP host does not show tools: verify the host's stdio configuration, the
  `tsa-mcp` path, and the host version; `tsa mcp manifest` alone is not host
  configuration.

TSA does not encrypt data, synchronize machines, authenticate arbitrary agents,
or sandbox trusted Python test commands. Do not store credentials or secrets
in tasks, brainstorms, knowledge, handoffs, or logs. Review all explicit
authorization and filesystem paths before allowing writes.

## Architecture and development

### Repository map

| Path | Responsibility |
|---|---|
| `tsa/` | CLI, schema/migrations, pre-production, knowledge, validation, adapters, MCP, and release metadata. |
| `tools/tsa_contract_check.py` | Deterministic contract, mode, and staged-skill health checks. |
| `tests/` | Standard-library unit/integration coverage for P0-P5 and TSA contract tooling. |
| `skills/tsaframework/` | Independently staged agent skill and its supporting Sprint/runtime/prompt/reference files. |
| `runtime/`, `prompt/` | Authoritative lifecycle contracts and Mode 0-4 prompt templates. |
| `# Sprint 0 - ...` through `# Sprint 9 - ...` | Architecture, operating system, standards, foundation, projects, shared knowledge, evolution, automation, memory, and governance responsibilities. |
| `last! AI CONTRACT.md` | The 50 governing AI Agreements. |
| `docs/` | Architecture, current state, decisions, roadmap, timeline, and audit evidence. |
| `GITHUB_DOCUMENTATION.md` | Extended installation and operational notes. |
| `pyproject.toml` | Package metadata, Python requirement, build backend, and `tsa`/`tsa-mcp` entry points. |

### State and migration

Project JSON schema v4 is stored per project. CLI reads migrate supported
schemas v1-v3 forward with a backup and preserve project identity; unknown
schemas and malformed state are explicit errors. Mutations use revision checks
and atomic replacement. Shared knowledge has its own JSON schema and path.
Atomic replacement is not a distributed lock; concurrent writers may receive
revision conflicts and must reconcile.

### Tests, contribution, and validation scope

Runtime code has no third-party dependencies. Tests use Python's standard
`unittest`; package builds use the PEP 517 backend and separate build frontend.
From a source checkout:

```bash
python -m unittest discover -s tests -v
python tools/tsa_contract_check.py health --root .
python tools/tsa_contract_check.py package --root skills/tsaframework
python -m tsa.cli release matrix --json
python -m tsa.cli release integrity --root . --json
```

For changes, first run the focused test, then the relevant full suite if shared
CLI/state or package behavior is affected. `tsa impact analyze` is heuristic
and intentionally reports unsupported/unknown relationships. Targeted
validation is not a substitute for platform tests or release acceptance.
Contributions should preserve the locked AI Contract, runtime, prompt routing,
and Sprint sources; include tests for changed behavior; report evidence and
remaining limits; and avoid adding agent-specific assumptions to TSA Core.

## Compatibility, limitations, and release verification

The compatibility command currently reports CLI/Core `1.7.5`, project schema
`4`, skill `1.7.5`, and adapter protocol `1.0`. Python 3.10+ is declared in
package metadata. A pure-Python wheel is intended to run across Windows,
Git Bash (Windows Python), Ubuntu WSL, native Linux, and macOS, but the
cross-platform release gate is not satisfied by static inspection alone.

Known limitations:

- Knowledge search is deterministic text/metadata matching, not semantic
  reasoning or contradiction detection.
- Change impact observes a subset of Python imports and test naming
  conventions; it is not universal dependency analysis.
- Validation executes only a small allowlist of Python commands and does not
  sandbox them.
- MCP transport is local stdio and currently read-only; it does not configure
  arbitrary MCP hosts.
- Agent skill discovery/installation is agent-version-specific.
- There is no cross-machine sync, hosted knowledge service, or credential
  management.
- TSA is private/internal only; no public open-source license is requested.
  The private release is not yet published, and the private repository and
  authorized team access have not been verified.

Release artifacts must be hosted only in a verified private repository with
authorized team access. A successful local test does not constitute a GitHub
Actions matrix result or a published private release.
