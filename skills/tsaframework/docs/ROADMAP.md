# Roadmap

## Release candidate: TSA CLI/Core 1.7.5

P0-P5 implementation is complete. The creator has locked the distribution
decision to private/internal use. Publication remains **blocked** until a
private repository and all required platform gates are verified.

Completed candidate work:

- Expanded the root README and added a versioned installation guide/release
  notes.
- Added a least-privilege Windows/Linux/macOS CI matrix with pinned GitHub
  Actions and no automatic publication.
- Built and inspected the 1.7.5 wheel, source distribution, and staged skill
  artifact.
- Verified the P0-P5 and staged skill suites, protected TSA sources, and
  Windows PowerShell, Git Bash, and Ubuntu WSL package/runtime smoke tests.
- Verified Python 3.10 wheel installation, CLI/MCP smoke, and both test suites
  in an isolated Ubuntu 24.04 Linux container.
- Aligned MCP tool advertisement with the bridge's implemented read-only
  operations; added human-readable validation-plan output coverage.

Remaining gates:

- Identify or provision a verified private repository and confirm creator/team
  access. The public `TSA-Framework` repository is not an allowed target.
- Run the candidate Windows/Linux/macOS CI matrix on that private repository;
  macOS remains untested.
- Verify private release installation and rollback with an authorized team
  account and confirm artifacts are inaccessible publicly.
- Complete final private-repository security, privacy, and Git diff review.
- Prevent transfer of the already-public historical ZIPs and project-specific
  example into the private repository. Candidate source snapshots and packages
  exclude them, but the tracked public source files and their historical
  commits remain accessible from the public repository.

Do not commit, push, tag, or publish while any required gate is blocked or
untested.

## Implemented phase boundaries

- **P0:** CLI version/doctor/init/status and project-local identity/state.
- **P1:** Schema migration, backup, sessions, tasks, bounded context, and
  handoff snapshots.
- **P2:** Brainstorming, explicitly authorized decisions, adaptive plans,
  safe scaffolding, and conditional ERD planning.
- **P3:** Project/shared knowledge lifecycle, provenance, reuse, impact
  analysis, and allowlisted targeted validation.
- **P4:** Agent adapter, staged Copilot skill routing, compatibility matrix,
  and MCP tool manifest.
- **P5:** Local stdio MCP bridge and live host/continuity acceptance. Host
  setup remains agent-version-specific.

Knowledge search remains deterministic metadata/text matching. Impact
analysis remains bounded and does not claim universal dependency coverage.
