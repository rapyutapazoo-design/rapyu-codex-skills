---
name: implementation-plan-writer
description: Use when Codex needs to turn prior consultation, design discussion, user decisions, refined requirements, or option tradeoffs into a structured implementation plan without making code changes. Produces a handoff-ready plan with goals, confirmed decisions, scope, implementation steps, risks, validation, and unresolved questions.
---

# Implementation Plan Writer

Use this skill to convert discussion into an implementation plan. The plan should help an implementer start work with the right context, while making any remaining ambiguity visible instead of silently filling it in.

## Core Rule

Do not edit files, run implementation commands, or write production-ready code while using this skill unless the user separately authorizes implementation after the plan is complete. This skill prepares the handoff; it does not perform the implementation.

## Workflow

1. Identify the source material.
   - Use the current conversation first.
   - Include prior consultant-mode recommendations, user refinements, explicit decisions, constraints, and rejected options when available.
   - If the user references an external artifact or file that is needed for the plan and its contents are not available, ask for it or mark it as an input gap.

2. Separate facts by confidence.
   - Treat explicit user choices as confirmed decisions.
   - Treat Codex recommendations as proposed direction unless the user accepted them.
   - Treat inferred details as assumptions.
   - Treat unresolved choices as open questions.

3. Decide the plan size.
   - Use a compact plan for small, single-module work.
   - Use the full template for feature work, architecture changes, multi-file edits, cross-system behavior, or work that needs handoff to another implementer.
   - Read `references/implementation-plan-template.md` when a full or reusable plan is useful.

4. Write the plan for implementation.
   - Start with the goal and the confirmed direction.
   - Make scope and non-scope explicit.
   - Order implementation steps so they can be followed sequentially.
   - Include validation steps that match the risk and blast radius.
   - Include risks, mitigations, and rollback or fallback notes when relevant.

5. Gate on unresolved issues.
   - If an unanswered question would materially change the implementation approach, put it near the top under "Blocking Questions" and ask the user before presenting a final plan.
   - If an unanswered question is minor, include it under "Open Questions" and state the working assumption.

## Output Guidance

- Prefer concrete nouns over meeting-summary language.
- Do not claim a decision is confirmed unless the user clearly made or accepted it.
- Do not invent file names, APIs, schemas, or test commands when the local context does not support them. Use "to be confirmed" or describe the discovery step.
- Keep implementation steps actionable, but avoid copy-paste-ready code.
- Include enough context that a fresh Codex thread or another engineer can continue from the plan.
- End with the next action: either ask for missing decisions, or state that the plan is ready for implementation authorization.

## Compact Format

For small tasks, use this shorter structure:

```markdown
## Goal
## Confirmed Decisions
## Scope
## Implementation Steps
## Validation
## Open Questions
```

## Full Template

For larger tasks, read and follow `references/implementation-plan-template.md`.
