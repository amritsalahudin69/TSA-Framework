# TSA Source-to-Capability Map

This map distinguishes documented architecture from implemented repository behavior.

| Sprint | Purpose | Authoritative source | Lifecycle role | Dependencies | Existing implementation | Missing implementation | Python validation | Activation |
|---|---|---|---|---|---|---|---|---|
| 0 | Define the TSA architecture and layer chain | `# Sprint 0 - TSA Architecture.md`, `docs/ARCHITECTURE.md` | Root architecture reference | None | Documentation and routing map | No runtime architecture engine | Health: required source and package structure | Mode 3; architecture changes |
| 1 | Define AI behavior, workflow, prompts, decisions, and documentation | `# Sprint 1 - Operating System.md`, `runtime/*`, `README for agent.md` | Kernel for every mode | Sprint 0 | Mode/runtime Markdown and prompt routing | No autonomous agent runtime | Health and mode resolution | Every task |
| 2 | Define project standards and lifecycle rules | `# Sprint 2 - Project Standards.md`, `docs/` foundation docs | Project compliance | Sprints 0-1 | Repository blueprint and lock status | Cross-project standard engine | Health; source presence | Mode 2-3; project changes |
| 3 | Define the project blueprint | `# Sprint 3 - Project Foundation.md`, `docs/*` | Foundation and evidence routing | Sprints 0-2 | Architecture, roadmap, decisions, current state, timeline | Blueprint generator | Health and test suite | Mode 3 |
| 4 | Map real repositories and extract verified project knowledge | `# Sprint 4 - Real Projects.md`, `docs/pipeline/AUDIT_GAP.md` | Evidence from real projects | Sprints 0-3 | Audit-gap documentation | Project portfolio and repository audit system | Health only | Repository audit or project task |
| 5 | Normalize reusable cross-project knowledge | `# Sprint 5 - Shared Knowledge.md` | Shared reusable knowledge | Sprints 0-4 | Shared responsibility described in docs | Knowledge libraries and extraction | None beyond source health | Reusable patterns |
| 6 | Improve knowledge through experience, review, and lessons | `# Sprint 6 - Knowledge Evolution.md`, `runtime/KNOWLEDGE_UPDATE.md` | Post-validation updates | Sprints 0-5 | Mode update matrix | Metrics and evolution store | None; future work | Completed implementation or review |
| 7 | Automate deterministic repetitive work | `# Sprint 7 - Automation System.md`, `tools/tsa_contract_check.py` | Validation and routing automation | Sprints 0-6 | One stdlib health/routing tool | Registry, generators, reporters | Unit tests and health command | Repeatable validation or routing |
| 8 | Build structured AI memory and context | `# Sprint 8 - AI Memory System.md` | Context, decision, and knowledge memory | Sprints 0-7 | Session/platform memory outside this package | Search, graph, registries, persistence | None | Architecture request only |
| 9 | Govern versions, validation, audit, and risk | `# Sprint 9 - Governance & Versioning.md`, `PATCH_MANIFEST.md`, contract | Final control layer | Sprints 0-8 | LOCKED sources, contract count, source inventory, health checks | Release, approval, backup, and dashboard systems | Health, tests, package validation | Every change |

## AI Contract

`last! AI CONTRACT.md` contains all 50 agreements. It governs project-first work, value, simplicity, safe change, incremental delivery, evidence, stop conditions, reuse, core freeze, context, implementation, and governance.

## Implemented capabilities

- Mode 0-4 prompt routing
- Five runtime lifecycle documents
- Five mode prompt templates
- Sprint 0-9 source routing
- 50-agreement integrity validation
- Required source and LOCKED marker checks
- Standard-library unit tests
- Package staging and package health validation

## Documented but unimplemented capabilities

- Automatic AI reasoning or code generation
- Persistent knowledge or memory search
- Knowledge graph, memory registry, and context engine
- Project/document/roadmap generators
- CI/release/approval and backup systems
- Character, film, game, and simulation production
