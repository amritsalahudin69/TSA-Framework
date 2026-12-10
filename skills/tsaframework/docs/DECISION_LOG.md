# Decision Log

## DEC-001 — Implement one integrated contract validator

Decision:

Add `tools/tsa_contract_check.py` instead of separate scripts for each Sprint or Markdown document.

Rationale:

The existing repository has one integrated lifecycle surface and no implementation tooling. One stdlib-only validator with health and mode subcommands is deterministic, maintainable, and sufficient for the established responsibilities.

Impact:

Sprint 7 automation is represented as repository validation and routing. Sprint 9 governance is represented by integrity checks. No visual-production TSA contract is added.

## DEC-002 - Stage an independent TSA skill package

Decision:

Create `skills/tsaframework/` in the repository, copy the authoritative TSA sources into it, and provide package validation before any global or user-profile installation.

Rationale:

Discovery is not readiness. A staged package allows framework completeness, 50-agreement preservation, Sprint 0-9 routing, and CLI metadata validity to be tested without changing the host environment.

Impact:

The repository now distinguishes the source repository from the installable skill package. Installation remains blocked until separately confirmed scope.

## DEC-003 — Add a project-local P0 TSA CLI

Decision:

Implement a small Python package and console entry point for `tsa version`,
`tsa doctor`, `tsa init`, and `tsa status`. Store state only in
`.tsa/project.json` owned by the nearest Git root or current directory.

Rationale:

The P0 mission requires persistent project identity and a reliable interface
without introducing autonomous memory or a global project registry. A
standard-library implementation preserves minimal dependencies and reversibility.

Impact:

P0 is executable without reading the full repository on normal invocations.
Future lifecycle, migration, backup, knowledge, and memory capabilities require
separate decisions and explicit implementation.

## DEC-004 — Extend P0 with project-local continuity

Decision:

Use schema v2, project/task revisions, project-local session/task collections,
bounded context output, and snapshot handoff JSON. Preserve P0 commands and
state discovery/atomic replacement behavior.

Rationale:

P1 requires persisted continuity without provider-dependent session IDs or full
transcripts. Optimistic revisions detect stale updates while re-reading state;
portable handoff JSON provides a snapshot without authority to mutate projects.

Impact:

P0 schema v1 is migrated on CLI read with a timestamped backup and preserved
project identity. Unknown schemas remain non-destructive failures. P1 establishes
the continuity surface while deferring external-agent integration and P2–P4 capabilities.

## DEC-005 — Add project-local P2 pre-production

Decision:

Extend state migration to schema v3 with brainstorm, decision, plan, and
generation-outcome collections. Add controlled lifecycle, explicit decision
authorization, adaptive plans, and project-root-contained scaffold writes.

Rationale:

P2 requires traceable project decisions and safe foundation generation. State
revisions preserve P0/P1 concurrency behavior while agent reasoning remains
responsible for alternatives and architecture judgment.

Impact:

P2 records remain project-local. Decisions require explicit authorization.
Scaffolding is previewed, conflict-aware, repeatable, and restricted to the
project root. P3 and P4 remain unimplemented.

## DEC-006 — Add governed P3 knowledge and targeted validation

Decision:

Add schema v4 knowledge records and reuse references, plus an independent
shared knowledge JSON store. Add deterministic metadata search and an allowlisted
targeted-validation runner.

Rationale:

P3 requires reusable verified lessons without cross-project state mutation.
Structured local storage and revision checks preserve project isolation while
avoiding an unnecessary database or external service.

Impact:

Knowledge promotion requires explicit authorization and evidence. Validation
commands are allowlisted; changed-file impact remains evidence-based and
bounded. P4 external-agent integration remains unimplemented.

## DEC-007 — Add P4 standards-compatible agent adapters

Decision:

Add a thin agent adapter protocol, Copilot CLI operational routing, an
MCP-compatible tool manifest, and verifiable staged release compatibility.

Rationale:

P4 requires distribution without duplicating TSA Core behavior or changing
protected agent installations. JSON adapters can reuse existing CLI operations
and clearly distinguish tested protocol compatibility from live host support.

Impact:

External-agent orchestration remains out of scope. Live cross-agent acceptance
is reported only when an actual second host is available and tested.

## DEC-008 — Complete P5 live integration

Decision:

Install P5 as a TSA-specific isolated Windows user CLI and personal Copilot
skill after timestamped backup and wheel preflight. Add a real local stdio MCP
bridge and report live host evidence only as tested.

Rationale:

P5 requires operational proof rather than manifest discovery alone. The bridge
delegates to TSA Core and rejects mutations; live host acceptance distinguishes
Copilot and Codex processes from protocol-only evidence.

Impact:

P5 CLI and skill version are `1.7.5`, storage remains schema `4`, and no
publishing or unrelated global configuration was performed.

## DEC-009 — Restrict TSA distribution to private/internal use

Decision:

The creator declared ownership of the original TSA Framework, Sprint 0-9,
50 AI Agreements, CLI, and original architecture and designated TSA for
private/internal use by the creator and authorized team members only.
`PRIVATE_INTERNAL_DISTRIBUTION` is the current mode.
`PUBLIC_OPEN_SOURCE_DISTRIBUTION` is not authorized. A public open-source
license is not requested and is not required for the private mode.

Rationale:

TSA contains internal engineering contracts and is not intended for public
distribution. Private access controls do not replace checks for secrets,
third-party material, or unrelated/unauthorized content.

Impact:

Release assets may be published only to a verified private repository with
authorized team access. Public repositories and public release assets are
prohibited unless the creator gives a new explicit instruction. No private
repository or private release is currently verified.
