# TSA Framework Skill Package Manifest

Status: STAGED
Version: 1.7.0
Scope: Independent TSA engineering lifecycle skill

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
- `examples/` — prompt examples.
- `promptingcontract.zip` — retained historical archive; not an execution source.

## Installation status

- Staged: this repository.
- Global or user-profile installation: NOT_PERFORMED.
- Intended user-profile path: `$env:USERPROFILE\.copilot\skills\tsaframework`.
- Installation scope requires separately confirmed authorization.

## Validation entry points

```bash
python tools/tsa_contract_check.py package --root skills/tsaframework
python -m unittest discover -s skills/tsaframework/tests -v
python tools/tsa_contract_check.py health --root skills/tsaframework
```
