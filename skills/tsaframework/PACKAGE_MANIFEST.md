# TSA Framework Skill Package Manifest

Status: STAGED
Version: 1.7.5
Scope: Independent TSA engineering lifecycle skill
Distribution: Private / Internal Only
Ownership: Creator-declared
Audience: Creator and authorized team members

## Package contents

- `SKILL.md` — concise skill orchestrator and invocation rules.
- `SOURCE_CAPABILITY_MAP.md` — source-to-Sprint-to-capability routing and implementation status.
- `last! AI CONTRACT.md` — authoritative 50 AI Agreements.
- `# Sprint 0 - TSA Architecture.md` through `# Sprint 9 - Governance & Versioning.md`.
- `README_FIRST.md`, `README for agent.md`, `README.md`, `GITHUB_DOCUMENTATION.md`, `PATCH_MANIFEST.md`.
- `runtime/` — mode selection, boot, execution, debug, knowledge update, and shutdown.
- `prompt/` — prompt selector and Mode 0-4 templates.
- `docs/` — architecture, current state, decision, roadmap, timeline, and audit-gap resources.
- `tools/` — the existing stdlib contract and routing validator.
- `tests/` — standard-library repository and package tests.
- `examples/` — retained in the source checkout but excluded from the
  distributable skill artifact because the current prompt example is
  project-specific.
- `promptingcontract.zip` — historical archive in the checkout, excluded from
  the distributable skill artifact because it embeds Git repository metadata.
- `.gitattributes` marks both tracked historical ZIPs `export-ignore`, so
  generated GitHub source archives omit them without deleting repository
  history. It also excludes the project-specific skill examples directory.

This package is not authorized for public distribution. Private distribution
requires a verified private repository and authorized team access. No public
open-source license is requested; standard secret, third-party, and
unauthorized-content checks still apply.

## Installation

- Install the extracted package into the user-level skill directory documented
  by the target agent; host paths and discovery rules differ.
- Preserve any existing personal skill installation and its local changes.
- This package contains no machine-specific installation path or runtime
  discovery state.

## Validation entry points

```bash
python tools/tsa_contract_check.py package --root skills/tsaframework
python -m unittest discover -s skills/tsaframework/tests -v
python tools/tsa_contract_check.py health --root skills/tsaframework
```
