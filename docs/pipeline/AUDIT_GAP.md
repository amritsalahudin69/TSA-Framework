# Audit Gap

## Resolved

- Repository health, mode routing, AI Agreement numbering, and staged-skill
  checks are implemented in `tools/tsa_contract_check.py`.
- The Python CLI implements project identity, continuity, pre-production,
  governed knowledge, targeted validation, adapters, and a read-only MCP
  stdio bridge through TSA CLI/Core 1.7.5.
- The staged skill includes Sprint 0-9, the 50-agreement AI Contract, runtime
  contracts, Mode 0-4 prompts, and a source capability map.
- Root README, detailed operational documentation, and a Windows/Linux/macOS
  CI workflow are present in the release candidate.
- The MCP manifest now advertises only the read-only tools implemented by the
  stdio bridge.

## Remaining release blockers

- No private repository is visible to the current GitHub API credential. The
  public `TSA-Framework` repository is not an allowed internal distribution
  target.
- Both historical ZIPs embed `.git` metadata, including a public remote URL,
  commit history, and contributor identity/contact fields; scans found no
  credentials or local absolute personal paths. `.gitattributes` excludes
  them from generated Git source archives, and CLI/skill packaging excludes
  them.
- The staged skill examples contain a real-project prompt. `.gitattributes`
  and skill packaging exclude those examples without deleting their source.
  These files remain directly accessible in the public repository; retain or
  remove them only with owner authorization.
- macOS and GitHub Actions remain untested. The workflow exists locally only;
  the public repository has zero workflows and zero runs. No private target is
  available to run the Windows/Linux/macOS matrix.
- The authenticated SSH account is `amritsalahudin69`; a dry-run confirms
  write access to the public repository, but that target is prohibited for
  internal release. The GitHub API credential reports `push: false`.
- The Sprint documents are LOCKED specifications and may evolve only through
  separately authorized governance.

## Distribution policy

- Distribution mode: `PRIVATE_INTERNAL_DISTRIBUTION`.
- Ownership: `Creator-declared` for original TSA Framework, Sprint 0-9, all
  50 AI Agreements, CLI, and original architecture (owner decision dated
  2026-12-10).
- Audience: creator and authorized team members only.
- `PUBLIC_OPEN_SOURCE_DISTRIBUTION` is not authorized. A public `LICENSE` file
  is not required for private/internal distribution.
- Normal checks for embedded secrets, third-party material, and
  unauthorized/unrelated content remain mandatory. The private mode does not
  override those checks.

## Materials and provenance

- TSA declares no runtime dependencies. The build backend is setuptools
  (`>=68`; the candidate build used 84.2.1, MIT). The temporary release
  frontend was `build` 1.6.1 (MIT). The pinned `actions/checkout` and
  `actions/setup-python` revisions are MIT-licensed. These tools are not
  bundled in the wheel, sdist, or skill ZIP.
- No vendored third-party runtime code was found. The unrelated real-project
  prompt is excluded from release archives but remains in the public source
  tree; do not include it in private release assets without separate
  authorization.
- The candidate wheel, sdist, and skill ZIP exclude both historical archives
  and project-specific examples. Local checksums match the current manifest.
- A private release, repository visibility, team membership, installation,
  rollback, and unauthenticated inaccessibility are not yet verified.
