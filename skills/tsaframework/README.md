# TSA Framework Skill Package

Version 1.7.5. This folder is the independently staged `tsaframework` agent
skill. It contains the governing AI Contract, Sprint 0-9 sources, capability
map, Mode 0-4 prompts, runtime contracts, validation tooling, tests, and
supporting operational documentation.

Distribution is `PRIVATE_INTERNAL_DISTRIBUTION`, with creator-declared
ownership, for the creator and authorized team members only. This package is
not authorized for public/open-source distribution.

## Install

Install an authorized copy of this directory into the skill directory
documented by the specific agent host. Obtain it only through the verified
private release or another owner-approved internal channel. For GitHub Copilot
CLI, the previously verified personal Windows location is:

```text
%USERPROFILE%\.copilot\skills\tsaframework\
```

Back up an existing TSA skill before replacing it. Do not copy this folder over
other skills. Start a fresh Copilot CLI process and verify discovery with
`copilot skill list --json`; discovery does not prove that the skill was
invoked or that its instructions were followed.

Other agents may use different directories or have no compatible skill loader.
Check the installed host's documentation; otherwise use the standalone TSA
CLI and its documented adapter/MCP interfaces. A manifest is not host
configuration.

## Contents and routing

- `SKILL.md` — concise lifecycle and governance entry point.
- `SOURCE_CAPABILITY_MAP.md` — source and capability routing.
- `last! AI CONTRACT.md` — authoritative 50 AI Agreements.
- `# Sprint 0 - ...` through `# Sprint 9 - ...` — Sprint responsibilities.
- `runtime/` — mode selection, boot, execution, debug, knowledge update, and
  shutdown contracts.
- `prompt/` — Mode 0-4 prompt templates and selector.
- `tools/` and `tests/` — deterministic contract/package checks.
- `docs/` and `GITHUB_DOCUMENTATION.md` — architecture, state, decisions,
  maintenance, and operational detail.

Begin with `SKILL.md`, then follow its mode-specific minimum context. The skill
is a general-purpose engineering system, not a visual-production framework.

Validate a source checkout with:

```bash
python tools/tsa_contract_check.py health --root .
python tools/tsa_contract_check.py package --root skills/tsaframework
python -m unittest discover -s tests -v
```

The CLI distribution is built separately from this skill package. MCP host
configuration and agent-specific skill discovery must be verified independently.
