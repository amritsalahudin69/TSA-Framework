# TSA Framework 1.7.5 Release Notes

**Release state: private/internal candidate; not published.**

- **Distribution:** `PRIVATE_INTERNAL_DISTRIBUTION`
- **Ownership:** Creator-declared
- **Audience:** Creator and authorized team members only
- **Public/open-source distribution:** Not authorized; no public license is requested.

This candidate aligns the TSA CLI/Core and staged `tsaframework` skill at
version 1.7.5. The storage schema remains 4, Core API metadata remains 1.0,
and agent adapter metadata remains 1.0.

## Included

- General-purpose project identity and isolated project state.
- Session/task continuity, bounded context, and portable handoff snapshots.
- Governed brainstorming, explicit decisions, adaptive pre-production, and
  conflict-aware scaffolding.
- Project/shared knowledge lifecycle, provenance, reuse, and targeted
  validation.
- Standards-compatible agent adapter and local read-only MCP stdio bridge.
- Windows, Ubuntu, and macOS CI matrix definition and installation
  documentation.

## Compatibility and security

- Python 3.10 or later; runtime has no third-party dependencies.
- The wheel is intended to be pure Python (`py3-none-any`).
- Knowledge, project state, and handoffs are local files. The MCP bridge is
  stdio-only and read-only.
- Historical repository ZIPs contain Git history and contributor metadata,
  remain tracked, and are excluded from local Git-generated source snapshots
  and release packages. A project-specific prompt retained in the source
  checkout is likewise excluded from candidate source snapshots and the skill
  ZIP; both remain directly accessible from the public source repository.
- Knowledge search is deterministic text/metadata matching. Impact analysis
  is bounded, not universal dependency analysis.
- Private/internal distribution does not require a public `LICENSE` file.
  Normal checks for secrets, third-party material, and unauthorized content
  remain mandatory.

## Validation status

Do not treat this candidate as a published release. The local P0-P5 suite
(37 tests) and staged skill suite (12 tests) pass on Windows and in an isolated
Python 3.10 Ubuntu 24.04 Linux container. Fresh-wheel CLI/MCP smoke tests also
pass in that container; previous Windows PowerShell, Git Bash, and Ubuntu WSL
smokes remain valid for the unchanged CLI wheel. macOS and GitHub Actions
results are still untested. Candidate assets have local SHA256 checksums, but
they are not published or accessible to the authorized team until a verified
private repository exists. The public `TSA-Framework` repository is not an
authorized release target.
