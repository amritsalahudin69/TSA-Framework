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
