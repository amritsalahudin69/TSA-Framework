---
name: tsaframework
description: Use TSA Framework for scoped engineering tasks. Routes requests through Modes 0-4, Sprint 0-9 requirements, the 50-agreement AI Contract, validation, debugging, knowledge evolution, governance, and shutdown.
---

# TSA Framework

Use this skill to execute engineering work under the TSA Engineering Operating System. TSA is a governance and context framework; it is not a character, film, game, or simulation project system.

## Invocation

Invoke TSA when a task benefits from a bounded engineering lifecycle, project standards, architecture governance, review discipline, debug-loop control, or traceable knowledge updates.

Do not use a heavy mode for a trivial task. Begin by loading `README_FIRST.md` and `runtime/MODE_SELECTOR.md`, then select the smallest mode that satisfies the objective.

## Mandatory lifecycle

```text
USER REQUEST
-> MODE SELECTION
-> CONTEXT LOADING
-> APPLICABLE SPRINT REQUIREMENTS
-> ENGINEERING DECISION
-> IMPLEMENTATION
-> VALIDATION
-> DEBUG LOOP
-> KNOWLEDGE EVOLUTION
-> GOVERNANCE
-> SHUTDOWN
```

## Runtime modes

| Mode | Use | Authoritative prompt | Required runtime |
|---|---|---|---|
| 0 | Quick answer, rewrite, translation, non-project task | `prompt/MODE_0_DIRECT.md` | No TSA load |
| 1 | Small bug or edit, usually 1-2 files | `prompt/MODE_1_MICRO_PATCH.md` | BOOT, EXECUTION, minimal context |
| 2 | Bounded feature or integration across a few files | `prompt/MODE_2_FEATURE_PATCH.md` | BOOT, EXECUTION, relevant architecture |
| 3 | Architecture, foundation, new project, large change | `prompt/MODE_3_FOUNDATION.md` | Core, Contract, standards, decision and roadmap context |
| 4 | Review or audit without implementation | `prompt/MODE_4_REVIEW.md` | Current state and review targets |

Resolve the mode with `prompt/PROMPT_SELECTOR.md` and `runtime/MODE_SELECTOR.md`. If scope changes, re-select the mode before adding work.

## Context loading

- Always honor `README_FIRST.md` and `README for agent.md`.
- Read only mode-required files.
- Use `runtime/BOOT.md` before execution and `runtime/EXECUTION.md` during execution.
- If validation fails, use `runtime/DEBUG_LOOP.md`; maximum five iterations.
- For knowledge updates, use `runtime/KNOWLEDGE_UPDATE.md`.
- Close with `runtime/SHUTDOWN.md`.

## Sprint routing

Use `SOURCE_CAPABILITY_MAP.md` to route the request. Load a Sprint only when its responsibility applies:

- Sprint 0: architecture and TSA system relationships.
- Sprint 1: operating-system, workflow, prompt, decision, and documentation rules.
- Sprint 2: project standards and reusable project rules.
- Sprint 3: project blueprint and foundation documents.
- Sprint 4: existing real-project evidence and repository audit.
- Sprint 5: reusable shared knowledge extraction.
- Sprint 6: knowledge evolution and lessons learned.
- Sprint 7: deterministic, repeatable automation.
- Sprint 8: structured memory and context, when implemented.
- Sprint 9: governance, versioning, audit, and risk.

Authoritative Sprint documents are the `# Sprint 0 -` through `# Sprint 9 -` Markdown files in this package.

## AI Contract

`last! AI CONTRACT.md` preserves the 50 AI Agreements and remains authoritative. Implementation must not:

- remove or renumber agreements;
- bypass project, evidence, or root-cause rules;
- add scope after the objective is complete;
- perform a full repository scan for a trivial task;
- replace AI judgment with Python automation.

## Engineering execution

1. Audit only relevant evidence.
2. Record the selected mode and file plan.
3. Apply the smallest justified change.
4. Preserve existing behavior unless the objective requires a change.
5. Validate with the smallest covering command and escalate only if needed.
6. If bugs remain, follow the debug-loop priority and five-iteration stop.
7. Update only the knowledge documents required by the mode.
8. Report status, evidence, residual risk, and the next step if one remains.

## Automation

The existing Python tooling provides deterministic repository and routing checks:

```bash
python tools/tsa_contract_check.py health --root <package-root>
python tools/tsa_contract_check.py mode 3
python -m unittest discover -s tests -v
```

Python is for validation and routing. It must not claim an engineering decision or implementation result.

## Knowledge, governance, and shutdown

- Architecture: `docs/ARCHITECTURE.md`
- Current state: `docs/CURRENT_STATE.md`
- Decisions: `docs/DECISION_LOG.md`
- Roadmap: `docs/ROADMAP.md`
- Timeline: `docs/TIMELINE.md`
- Audit gaps and bugs: `docs/pipeline/AUDIT_GAP.md` and `docs/pipeline/debug-log.md` when applicable.
- Governance: Sprint 9, the AI Contract, source inventory, and validation results.

Every change should have evidence, validation, a version/source reference, and only the necessary documentation update. At shutdown, stop after the final report and do not introduce new scope.

## P4 Operational CLI

Use the installed or source `tsa` CLI instead of reproducing TSA state logic in
agent prompts. Discovery and bounded operations use JSON-compatible output:

```text
tsa agent discover --json
tsa agent context --task <id> --session <id> --mode 3 --json
tsa agent handoff --task <id> --session <id> --output handoff.json --json
tsa mcp manifest --json
tsa release matrix --json
tsa release integrity --root <package-root> --json
```

The TSA Core remains authoritative. Agent skill text is routing metadata, not
an implementation of project state or knowledge governance.

## P5 Live Integration

Use the verified `tsa-mcp` stdio bridge only when an MCP host is actually
available. The bridge exposes read-oriented TSA operations and rejects mutation
tools unless handled by a separately authorized host workflow.

```text
tsa-mcp
tsa agent discover --json
tsa release matrix --json
tsa release integrity --root <package-root> --json
```
