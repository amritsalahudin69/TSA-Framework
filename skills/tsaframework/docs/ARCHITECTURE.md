# TSA Prompting Contract Architecture

Status: IMPLEMENTED

## System

The skill is an engineering lifecycle system composed of authoritative Markdown contracts and deterministic Python tooling.

```text
User request
  -> runtime/MODE_SELECTOR.md
  -> runtime/BOOT.md
  -> prompt/MODE_<n>_<NAME>.md
  -> analysis / planning / execution
  -> runtime/EXECUTION.md
  -> validation
  -> runtime/DEBUG_LOOP.md when needed
  -> runtime/KNOWLEDGE_UPDATE.md
  -> governance
  -> runtime/SHUTDOWN.md
```

## Components

- Sprint 0–9: architecture, operating system, standards, foundation, projects, knowledge, evolution, automation, memory, and governance specifications.
- `last! AI CONTRACT.md`: governing behavior contract.
- `runtime/`: lifecycle implementation documents.
- `prompt/`: the prompt routing surface.
- `tools/tsa_contract_check.py`: deterministic health, routing, and integrity validation.
- `tests/`: repository health regression tests.
- `skills/tsaframework/`: staged independent skill package with SKILL.md, complete authoritative sources, source-to-capability map, and package tooling.
- `GITHUB_DOCUMENTATION.md`: installation, invocation, and maintenance documentation.

## Responsibility boundaries

Markdown defines authoritative policy and workflow. Python tooling validates repository structure and routing; it does not select engineering decisions or impersonate AI reasoning.
