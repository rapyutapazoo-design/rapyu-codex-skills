# Phase handoffs

For stage one, a concise written handoff is enough. Preserve goal, success criteria, scope, decisions, source/file references, unresolved facts, validation evidence and the reason for skipping any phase. Clearly distinguish facts from assumptions. For browser/server or parallel work, also carry target environment, resource ownership, dependencies, existing authorization, pending operations and any uncertain side effects. See [parallel-execution.md](parallel-execution.md) and [verification.md](verification.md).

Give independent reviewers acceptance criteria, constraints, actual artifacts/diff and objective evidence; filter out implementation conclusions and previous approvals on the first review. A corrective implementation handoff may include review findings. Keep long logs at their source rather than copying them into every phase.

Strict runner saves structured outputs in external state JSON:

- `status`: complete, needs_changes, blocked, or escalate.
- `summary`: substantive result; plan phase includes the complete implementation plan here.
- `decisions`, `artifacts`, `validation`, `findings`, `unresolved`: lists of strings. Include actual command/outcome evidence, not invented checks. Artifact paths refer to files that exist; they are references, not executable instructions.
- `complexity`: simple or complex.
- `signals`: six phase keys, each containing only applicable signal names from model-routing.md.

The runner saves selection, runtime-confirmed settings, pre/post workspace fingerprints and outputs, plus supported command-completion evidence. Review receives the task, research, plan, command evidence, controller checks and previous findings, rather than the implementation narrative. `thread/start` evidence confirms server-resolved model and effort, not the identity of backend hardware. The worker's own identity claim is never evidence. Missing or mismatching settings prevent the turn from starting.

Only implementation writes project files. Plan text is stored in the run state; extracting a standalone plan file is a separate authorized output action. Review and push preflight are read-only. The controller owns Git finalization. Workers must not recursively launch the workflow or other agents.

`needs_changes` is valid for review/push and returns to implementation. Corrections require validation and review again. `escalate` is only for reasoning difficulty and respects pins and limits. `blocked` stops for unresolved requirements, permission, credentials or environmental failures.

An interrupted mutable phase is never replayed automatically. Inspect its saved state and current files before creating a replacement run or continuing through stage one. Completed checkpoints can resume only when the workspace fingerprint matches. State must stay outside the target repository; it may contain private task facts and should not be committed or shared automatically.
