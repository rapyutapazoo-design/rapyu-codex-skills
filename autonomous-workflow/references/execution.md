# Strict six-phase execution

Use when the task requires actual phase-specific model execution. `scripts/run_workflow.py` uses Python 3.9+ standard library and the installed `codex app-server --stdio`. It reuses Codex authentication; it does not create an API billing integration or modify global model configuration.

The six AI phases remain **sequential and Git-only**. Explicitly configured controller checks can run concurrently when their resource declarations are disjoint. Use normal mode for browser/server operations and parallel delegation. There is no browser authentication bridge, remote resource scheduler or automatic restart of mutable phases.

## Preconditions

- A clean Git repository root on a named branch with an existing commit. Preserve current user work; do not stash/reset/commit it just to satisfy this condition. Use an isolated checkout or stage-one orchestration instead.
- Codex app-server with `initialize`, `model/list`, `thread/start`, `turn/start` and item/turn completion notifications. Protocol mismatches stop the run.
- An external state directory, outside the target repository. Store task and policy files outside the repository or commit them intentionally before intake.
- Normal platform permission to run Codex. Interactive approval/user-input requests stop; the runner does not auto-approve or remove sandbox restrictions.

## Start and resume

From the skill directory:

```bash
python3 scripts/run_workflow.py --repo /absolute/project \
  --task-file /absolute/run/task.txt --state /absolute/run/state.json
```

Default is research through review, with push recorded as skipped. The task file is the user's authorized work request. All six phases remain represented; no separate validation phase exists.

Optional `--project-policy` and `--request-policy` layer policy JSON. Without an explicit project path, `.autonomous-workflow/model-policy.json` is read if present. `--codex` selects the executable; `--timeout` bounds each phase (default 1800 seconds).

For an explicitly authorized commit and push, add all three:

```bash
--push-remote origin --push-branch codex/my-change --commit-message 'feat: implement requested change'
```

These arguments are authorization inputs, not permission discovery: set them only when the user's request already permits that action and destination. The branch must already be checked out and the remote configured with exactly one push URL. No force push, automatic tag following or recursive submodule push. Read-only push preflight uses its selected model; the controller performs commit and push. Review is repeated after changes. The committed tree and remote commit are verified. An existing destination must point to the starting commit; a new branch must start at an already published remote branch tip. Pre-existing unpublished history and empty remotes require separate review/publication in normal mode before a strict push run. This conservative check is repeated before finalization; remote drift stops the run.

Resume a saved checkpoint:

```bash
python3 scripts/run_workflow.py --repo /absolute/project \
  --state /absolute/run/state.json --resume
```

Resume uses the saved task, policy and authorization. It accepts ready phase boundaries when the workspace fingerprint matches, and reconciles an uncertain push using the actual saved push URL. A completed run is not repeated. Policy changes need a new run.

**Ordinary resume is intentionally limited to phase boundaries.** A running/blocked phase or uncertain commit is not blindly replayed. After inspecting the pending request, saved state and current workspace, for an interrupted read-only phase only, `--resume --resume-readonly` explicitly permits retry when its saved workspace fingerprint is unchanged; it does not retry implementation or Git finalization and does not resolve credentials/approvals automatically. Inspect the state, current diff and validation artifacts; preserve partial edits and continue via stage one. Alternatively, explicitly reconcile the work into a clean isolated baseline and create a new run. Never delete partial work or manually change a state to complete merely to unblock execution.

## Controller verification commands

Use `--checks-file /absolute/run/checks.json` to register authorized verification commands. The file is external to the repository unless intentionally committed. Example:

```json
{
  "version": 1,
  "max_workers": 2,
  "checks": [
    {"id": "unit", "argv": ["python3", "-m", "unittest", "discover"], "resources": ["workspace"], "timeout": 300}
  ]
}
```

Unknown fields are rejected. Each check has a unique lowercase slug ID and nonempty argument array, with optional nonempty resource names and timeout (default 300 seconds, maximum 3600). `max_workers` defaults to 2 and accepts 1–4. Omitted resources share the workspace resource. Checks sharing a resource serialize; disjoint declarations may overlap up to `max_workers`. Resource declarations are an operator responsibility, not automatic isolation or a global lock. Do not declare shared DB/account/ports independent merely to gain parallelism.

Commands execute on the controller host in the repository directory, **outside the Codex worker sandbox**, under the launcher's permissions. No shell interpolation is performed. Configure only already-authorized commands and review their scripts for external effects; a `checks` label does not make a command read-only. Do not put credentials in arguments or output. Private logs are stored outside the repository under `<state filename>.checks/<history index>/`.

Checks run after implementation and before review. Tracked/untracked workspace drift during verification stops the run. A completed check with a nonzero exit returns to implementation within the configured correction bound, then runs again. Use this path only for checks whose fixture setup and effects are safe to repeat. Timeouts or launch errors stop for inspection of environment and possible side effects; they do not automatically replay. Exhausting the correction bound stops completion. Passing command exits establish observed execution, not complete coverage or correctness of the tests. Without configured checks, validation remains `model_reported`; do not report independently verified tests from worker prose alone.

## Guarantees and boundaries

- Model catalog validates permitted model/effort pairs. `thread/start` must return the same model and effort plus the expected sandbox before `turn/start`. This confirms server-resolved configuration; it does not independently attest backend model hardware.
- Research, consult, plan, review and push preflight use read-only sandbox; implementation uses workspace-write. Approval policy remains on-request. Parent/system permission restrictions still apply, and connected service permissions are not replaced by filesystem sandboxing.
- On a user-input or approval request, state becomes `waiting_input` with the method, bounded question/context fields and `live_request_closed: true`. The ephemeral request has ended; saved state cannot answer it. Continue through normal mode or, after resolving the cause and inspecting side effects, explicitly retry an eligible read-only phase. Full command/approval payloads and credentials are not retained; some requests must be reproduced to obtain their details.
- On POSIX, adapter shutdown terminates its owned process group, including remaining children. Independently detached or remote jobs require separate target-state reconciliation.
- Worker output is schema-checked, with bounded reasoning escalation (default one per phase) and review corrections (default two). No automatic retries of failed mutable turns. Fixed pins never auto-escalate.
- Structured handoffs are saved in state, including the plan text. State contains task facts and should be kept private. Supported command-completion metadata is retained separately from worker validation claims; raw protocol/tool logs are not saved. Review inputs are filtered to requirements, design constraints and objective evidence rather than the full implementation narrative.
- A state lock prevents two processes from consuming the same run. Avoid separate runs or manual edits in the same checkout: fingerprints detect drift, but are not a filesystem transaction or exclusive workspace lock.
- Only a clean baseline is accepted so unrelated starting changes cannot be staged. Worktree fingerprints include HEAD, branch, index diff, worktree diff and untracked contents. Ignored files are outside the reviewed Git payload.
- The secret scanner checks added diff lines and untracked contents. It is heuristic; review still needs judgment. Scanner failure prevents finalization.
- Commit hooks may run according to existing Git configuration. If they change the committed tree or leave new worktree changes, push stops for review. No hook trust or sandbox bypass is added.

## Verification

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

Tests use local temporary Git repositories and bare remotes. They cover pinning, precedence, availability, escalation, review correction, secret scanning, stale resume, resolved-model mismatch and push idempotency/destination scope. Live adapter smoke tests should use a read-only, tool-free request before authorizing real modifications; do not mistake mock workflow tests for a live six-phase model run.

To disable strict execution, use the stage-one skill directly. No global Codex configuration needs rollback.
