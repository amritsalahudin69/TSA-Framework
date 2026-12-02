# Decision Log

## DEC-001 — Implement one integrated contract validator

Decision:

Add `tools/tsa_contract_check.py` instead of separate scripts for each Sprint or Markdown document.

Rationale:

The existing repository has one integrated lifecycle surface and no implementation tooling. One stdlib-only validator with health and mode subcommands is deterministic, maintainable, and sufficient for the established responsibilities.

Impact:

Sprint 7 automation is represented as repository validation and routing. Sprint 9 governance is represented by integrity checks. No visual-production TSA contract is added.
