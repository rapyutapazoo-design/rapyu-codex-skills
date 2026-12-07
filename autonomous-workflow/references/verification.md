# Verification and completion

At intake, define observable acceptance conditions and relevant authorized actions. For each condition, retain the observed result and reference to evidence; distinguish verified, failed, unverified and not applicable. Do not create extensive bureaucracy for a trivial task.

| Work | Useful evidence |
|---|---|
| Research | Source URL/path, retrieval context/time when relevant, supported findings |
| Code/test | Assessed revision or workspace fingerprint, command, exit status and relevant output |
| Browser operation | Target, intended change, observed saved/result state; screenshot if helpful |
| Server operation | Destination/environment, version or operation ID, observed post-operation state |

Worker prose alone is a claim, not independent proof. Prefer tool/command results or rereading the resulting state. No relevant test exists: choose a proportionate alternative check and state its limit; do not invent a test pass. Failed tests cannot be relabeled as success merely because a command also printed a success string. When changes occur after checking, repeat affected checks against the new version.

For independent review, supply requirements, constraints, actual artifacts/diff and objective evidence without leading with implementation conclusions. Review substantive behavior, not only a checklist. Resolve findings with bounded correction cycles and report genuine blockers. If the user explicitly requests delivery with a known failure in normal mode, retain that failure and the unmet conditions in the report; never label it verified success. Do not rewrite strict-runner state or bypass its failed-check gate to force delivery.

## Uncertain operations and checkpoints

Retain enough state to identify completed work, pending work, resource owners and uncertain side effects. Before retrying a timed-out write, inspect the actual target using a stable operation/record identity. If success cannot be established and repetition could duplicate effects, leave that operation pending and seek only the missing input needed to resolve it. Never mark completion or manually alter saved status to bypass reconciliation.

Normal-mode handoffs can be concise written records. Strict-runner checkpoints and read-only recovery have narrower guarantees documented in [execution.md](execution.md); they do not implement general browser/server recovery.

## Strict command evidence

Explicit `--checks-file` commands run after implementation and before review on the controller host; their exit results provide controller-observed evidence. See [execution.md](execution.md) for the schema, host-permission boundary, log location and bounded correction behavior. With no checks configured, validation is model-reported. Configured checks can parallelize only when their declared resources do not conflict; this is separate from the sequential AI phases.

The strict adapter can retain app-server command-completion metadata as evidence, associated with the phase and workspace fingerprint. Distinguish controller-observed command results from the worker's `validation` strings. Missing evidence or a failed command must be resolved or accurately disclosed, not silently counted as a successful test. Follow the implemented runner gate; this evidence is not a universal proof that every acceptance condition was tested or that a test was correctly designed.

Store only needed evidence, avoid secrets and full raw logs, and keep private state outside the repository. Final reporting names the result, meaningful verification and limitations. Report commit/push only if actually performed.
