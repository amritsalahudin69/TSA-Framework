# Current State

Status: P0-P5 implemented; private/internal 1.7.5 candidate is not approved or published.

## Distribution decision

- Distribution mode: `PRIVATE_INTERNAL_DISTRIBUTION`.
- Ownership: Creator-declared for the original TSA Framework, Sprint 0-9,
  50 AI Agreements, CLI, and original architecture.
- Audience: creator and authorized team members only.
- Public/open-source distribution is not authorized. A public `LICENSE` file
  is not required for this private mode; secret, third-party, and
  unauthorized-content checks remain required.
- The public `TSA-Framework` repository is not an allowed release target.

## Compatibility baseline

- TSA CLI/Core: 1.7.5
- Project storage schema: 4
- Core API metadata: 1.0
- Agent adapter protocol: 1.0
- Staged `tsaframework` skill: 1.7.5
- Protected TSA contracts: LOCKED

## Implemented system

- The authoritative TSA system includes Sprint 0-9, the 50-agreement AI
  Contract, Mode 0-4 prompts, runtime contracts, and the staged skill package.
- `tools/tsa_contract_check.py` checks repository health, mode routing, and
  staged package structure.
- The `tsa` Python CLI supports project identity/isolation, sessions, tasks,
  bounded context, portable handoffs, brainstorms, approved decisions,
  adaptive pre-production, conditional ERD plans, knowledge governance,
  change impact, and allowlisted targeted validation.
- Project schemas v1-v3 migrate to schema v4 with backup. Malformed or unknown
  schemas are rejected.
- Shared knowledge is stored separately from project state and requires
  explicit evidence and authorization for promotion.
- `tsa-mcp` is a local stdio JSON-RPC bridge. It advertises only implemented
  read-only status, context, knowledge search, validation-plan, and handoff
  inspection tools.
- Agent adapters and the Copilot skill provide integration surfaces; they do
  not imply automatic configuration for every host.

## Candidate validation evidence

- P0-P5 Python suite: 37 tests pass on Windows Python 3.14.
- Staged skill suite: 12 tests pass.
- Root health, staged package health, mode routing, and compatibility checks
  pass.
- A 1.7.5 wheel and source distribution were built and inspected.
- Fresh wheel installs and lifecycle/MCP smoke tests pass in Windows
  PowerShell, genuine Windows Git Bash, and Ubuntu 24.04 WSL using Linux
  Python 3.12.
- The skill package was independently staged for ZIP distribution; the
  historical embedded repository archive is excluded from that artifact.
- The final candidate ZIP excludes the historical archives and project-specific
  examples. Python 3.10 install, CLI, MCP, health checks, and both test suites
  pass in an isolated Ubuntu 24.04 Linux container hosted by the available
  WSL2 Docker engine.
- The README and per-platform installation guide were checked for balanced
  code fences and valid relative links.

## Release blockers

- No suitable private repository is visible to the current GitHub API
  credential. The public canonical repository is explicitly not an
  distribution target.
- Both tracked historical ZIPs contain `.git` metadata, including a remote
  URL, commit history, and contributor identity/contact fields. Scans found
  no credentials or local absolute personal paths. `.gitattributes` excludes
  them from generated Git source archives; wheel, sdist, and skill ZIP
  packaging also excludes them. Project-specific skill examples are likewise
  excluded from candidate packages. The archives and examples remain directly
  accessible in the public source repository.
- The private-target CI matrix has not run; macOS remains untested. The public
  canonical repository has zero workflows and zero workflow runs.
- The authenticated SSH account is `amritsalahudin69`; a dry-run confirms it
  can create a ref in the public repository, but that repository must not be
  used for this internal release. The GitHub API credential reports
  `push: false`, and no private repository is visible to it.
- No private tag or GitHub Release exists for 1.7.5. Authorized team access,
  installation, and rollback on a private target remain unverified.
- No release commit has been made; the working tree contains the in-progress
  P0-P5 candidate and release changes.

No push, tag, or release publication has occurred. The candidate must remain
blocked until a verified private repository is available and all technical
release gates have evidence of PASS.
