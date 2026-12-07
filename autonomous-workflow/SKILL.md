---
name: autonomous-workflow
description: Execute authorized code, browser and server work end to end with bounded parallel investigation, evidence-based verification and phase-specific model selection. Use for 「自律実行して」「オートフロー」「auto-flow」「調査から実装まで」; do not start implementation for consultation or planning-only requests.
---

# Autonomous Workflow

Complete authorized work with minimal interruptions. Keep these six internal phase keys for compatibility:

**調査 / research → 方針検討 / consult → 計画 / plan → 実行 / implement → 検証・レビュー / review → 引き渡し / push**

For code work, execution means implementation and delivery can include authorized Git finalization. For information or browser/server tasks, use the same conceptual flow without inventing code changes or Git work.

Inspired by `rapyutapazoo-design/claude-auto-flow` and `rapyutapazoo-design/claude-skills`.

## Choose execution mode

- **Stage one — skill orchestration (default):** Run in the current task. Read [model-routing.md](references/model-routing.md), resolve settings before each phase, and apply them to suitable independent subagent work. This skill authorizes bounded delegation where it is useful and allowed by the runtime. While a worker runs, do useful independent coordination/verification locally. Do not spawn agents merely to simulate a model switch. Preserve the parent model when no supported switch/delegation is possible and record `not_applied` or `unverified`, not successful switching.
- **Stage two — strict execution:** When every phase must use a verified model/effort pair, read [execution.md](references/execution.md) and use the runner. It uses the installed Codex app-server, checks resolved settings before work, and persists state. Do not silently move work to a separately billed API. Remains sequential and Git-only; no strict parallel scheduler or browser-login/interactive-approval bridge is implemented. Requires a clean Git checkout; use stage one for browser/server operations and work already containing user edits.

Model names live in `config/model-policy.json`, not in this workflow. Defaults are a starting mapping, not a claim about exact price. Verify availability against the runtime catalog. Explicit user choices take priority.

## Intake and operating tools

Discover the tools, connected surfaces, permissions and supported model settings actually available in this run. Establish target environment (local/staging/production), existing authorization, success criteria and any shared resources before starting operations. An unavailable capability is a limitation to handle, not a reason to fabricate access, change global settings or purchase a service.

Read only the relevant references:

- Independent tools, delegated reasoning or test workers: [parallel-execution.md](references/parallel-execution.md). Default to the parent plus at most two child agents, within actual runtime limits.
- Chrome, in-app browser or repeatable UI tests: [browser-operations.md](references/browser-operations.md).
- Remote logs, commands or service operations: [server-operations.md](references/server-operations.md).
- Completion criteria, evidence and uncertain operation recovery: [verification.md](references/verification.md).

## Six phases

| Phase | Normal capability | Outcome and completion condition |
|---|---|---|
| research | Light to standard | Establish goal, success criteria, scope and risk; gather relevant files, sources, constraints and unknowns. |
| consult | Higher reasoning | Compare meaningful alternatives; choose a direction with reasons and assumptions. |
| plan | Between standard and higher reasoning | Produce a plan covering files, steps, checks, fallback and unresolved decisions. |
| implement | Standard | Execute authorized changes or operations and meaningful validation; preserve unrelated user changes. |
| review | Standard or above | Check actual outputs and validation evidence against requirements; review changes and resolve findings. |
| push | Light to standard | Deliver verified results; perform Git finalization only when requested, confirming destination and content. |

Skip phases that add no value or fall outside the request, and record why. For non-code work, record Git push as not applicable and deliver the requested result. Strict runner executes the first five phases and skips push unless authorized; trivial work is better served by stage one. Intake belongs to research, tests to implementation, safety scanning to review, and final reporting follows the last executed phase. Do not create extra top-level phases.

Before editing, say what files will change. Use existing domain skills when useful. Consultation/planning phases do not revoke implementation authorization already given by the user.

## Model selection and handoff

Read [model-routing.md](references/model-routing.md) for fixed/auto/hybrid modes, candidate mapping and escalation signals. Read [phase-handoff.md](references/phase-handoff.md) for outputs, model evidence and checkpoint rules. Carry confirmed decisions and validation evidence forward, not raw logs or presumed approvals.

Escalate only for reasoning difficulty. Permission, credential, network and safety failures need their actual cause addressed. Do not change fixed selections without authorization. Keep corrections and escalation bounded by policy.

## Review and push

For all tasks, map each acceptance condition to observed evidence and disclose anything unverified. For code/Git work additionally:

- Review the diff, Git status, tests and untracked file contents. Run `scripts/check_sensitive_diff.py` locally before Git finalization. This is a heuristic scan, not proof that no secrets exist; investigate findings rather than ignoring or auto-redacting them.
- Findings return to implementation, followed by necessary tests and another review. If changes occur after review, re-review affected changes before push.
- Commit and push only when requested. Stage only intended files, use a concise Conventional Commit message, and verify the destination and result. Never force-push as an automatic fallback.
- An implementation request alone does not authorize push, email, publishing, deleting unrelated data or spending through a new service. Existing approval remains valid; do not ask again solely because the phase changed.
- If no remote exists, perform a requested local commit if appropriate and report push unavailable. The strict runner instead requires an explicit configured destination before starting a push-authorized run.

## Failure and completion

Use [question-policy.md](references/question-policy.md) only for material ambiguity or missing authorization. Follow the actual question tools available in the current mode. Retry a transient read-only operation at most once when useful; inspect side effects before retrying writes. Stop bounded loops with an actionable explanation.

Report changes or collected information, validation, phase skips, model application limitations and unresolved issues. Distinguish observed success from a worker’s unverified report. Summarize parallel work and resource conflicts only when they affect the outcome. Include commit/push details only when performed. Do not claim success from a configured model name alone.
