# Model routing

The default configuration is `config/model-policy.json` (JSON, Python standard library only).

## Precedence and modes

Merge defaults → project `.autonomous-workflow/model-policy.json` → explicit request policy. Object keys merge; arrays replace. `fixed` pins every phase, `auto` uses profiles, `hybrid` uses phase pins where present and profiles elsewhere (default). A request-level model+effort override beats all modes and does not inherit another pin's fallbacks.

Each profile is an ordered list of `{model, effort}` candidates. These are explicitly permitted availability alternatives, not a sorted price catalog. Each phase defines `profile`, `complex_profile`, `escalated_profile`, `signals`, and optionally `fixed` and `fallbacks`. Unknown fields, unsupported phases, invalid effort and unlisted candidates fail closed. Fixed mode requires a pin on all six phases. Null does not remove a pin; choose auto mode or supply a complete replacement policy at its source.

Default mapping (editable; verify against the runtime):

| Level | Preferred model / effort |
|---|---|
| light | gpt-6-luna / low; configured 5.6 fallbacks |
| standard | gpt-6-sol / medium; configured 5.6 fallbacks |
| balanced | gpt-6-sol / high; configured gpt-5.6-sol / high fallback |
| high | gpt-6-astra / high |
| deep | gpt-6-astra / xhigh |

`balanced` is the plan-writing midpoint: standard model with higher reasoning. Consult uses a stronger model with high reasoning. Review starts at balanced. This is a qualitative mapping, not a mathematical midpoint or a price guarantee.

## Phase rules

| Phase | Simple → complex | Escalation signals → higher profile |
|---|---|---|
| research | light → standard | conflicting_sources, complex_code_trace, unfamiliar_technology → high |
| consult | high → high | architecture_change, ambiguous_requirements, multi_system_impact → deep |
| plan | balanced → balanced | data_migration, compatibility, complex_dependencies → high |
| implement | standard → standard | difficult_bug, concurrency, large_refactor → high |
| review | balanced → balanced | authentication, authorization, sensitive_data, data_loss → high |
| push | light → standard | No reasoning escalation; problems return to review/implementation |

Classify task complexity at intake and update it from evidence. A narrow conventional change is simple; broad tracing or coupled work is complex. These signals are the accepted higher-capability conditions, not authorization for side effects. Automatic selection with signals starts at the escalated profile. At most one retry-driven escalation per phase is allowed by default. Fixed selections ignore initial escalation signals and cannot auto-escalate. A fixed retry request stops instead.

## Stage one use

Obtain available models and supported efforts from the runtime tool metadata or an actual app-server `model/list` response. Do not use model self-identification. The resolver accepts `{data: [{model, supportedReasoningEfforts: [{reasoningEffort}]}]}`. Save that catalog outside the target repo when using the CLI.

`python3 scripts/resolve_model.py research --catalog /absolute/catalog.json`

Optional arguments: `--project-policy`, `--request-policy`, `--complexity complex`, repeated `--signal`, `--escalation 1`, or paired `--model` and `--effort`. Explicit project paths must be provided to this resolver; the strict runner discovers the conventional project path automatically.

Pass the resolved model and effort to a supported independent worker spawn. Use only the context-fork mode that supports explicit overrides in the current runtime (full-history forks may inherit settings). If switching is unsupported, keep working under existing authorization and disclose `not_applied`. Do not claim an effective model when only a requested model is known.

## Workload and concurrency

The six phase keys remain unchanged for backward compatibility, including non-code normal-mode work. Use the relevant phase profile for delegated reasoning; a browser controller or test process does not need its own AI model merely because it is a separate tool. Default to bounded parent-plus-two delegation as described in [parallel-execution.md](parallel-execution.md). First reduce unnecessary context and overlapping tasks, then assess completion quality, latency and consumption before changing model policy. Availability catalogs establish support, not current price or a universal quality ranking.

## Failure behavior

Use only configured candidates whose model and effort appear in the runtime catalog. No available candidate means stop selection; do not silently substitute parent/default models in strict execution. Fixed pins have no fallback unless `fallbacks` is explicitly configured. Review corrections default to two cycles. Network errors and approvals do not consume reasoning escalation or trigger a larger model.
