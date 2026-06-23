# Implementation Plan Template

Use this template for feature work, architecture changes, multi-file edits, cross-system behavior, or handoff-ready implementation plans. Omit sections that add no value for the specific task, but preserve the distinction between confirmed decisions, assumptions, and open questions.

```markdown
# Implementation Plan: [Short title]

## Goal
[One or two sentences describing the outcome the implementation should achieve.]

## Background
[Briefly summarize the consultation, accepted direction, and why this work matters.]

## Confirmed Decisions
- [Decision the user explicitly made or accepted.]
- [Decision from prior discussion that is no longer open.]

## Blocking Questions
- [Question that must be answered before implementation can start.]

## Scope
- [Behavior, files, components, workflows, or interfaces expected to change.]

## Non-Scope
- [Related work that should not be included in this implementation.]

## Assumptions
- [Working assumption that is reasonable but not explicitly confirmed.]

## Implementation Approach
[Describe the chosen approach and how it satisfies the decisions and constraints.]

## Implementation Steps
1. [Discovery or context-gathering step, if needed.]
2. [First concrete implementation step.]
3. [Next concrete implementation step.]
4. [Documentation, migration, cleanup, or integration step if relevant.]

## Impacted Areas
- [Module, file group, API, UI flow, data model, test area, or operational process.]

## Validation Plan
- [Static checks, unit tests, integration tests, manual QA, visual checks, or review steps.]

## Risks And Mitigations
- Risk: [What might go wrong.]
  Mitigation: [How to reduce or detect it.]

## Rollback Or Fallback
[How to back out, disable, or narrow the change if implementation fails or behavior regresses.]

## Open Questions
- [Non-blocking question or follow-up decision.]

## Ready-To-Implement Checklist
- [ ] Confirmed decisions are separated from assumptions.
- [ ] Scope and non-scope are explicit.
- [ ] Steps are ordered and actionable.
- [ ] Validation covers the main behavior and likely regressions.
- [ ] Blocking questions are resolved or clearly called out.
```

## Section Guidance

- Use `Blocking Questions` only for issues that change the implementation path.
- Use `Open Questions` for minor uncertainties that can be resolved during implementation.
- Use `Assumptions` when a plan can proceed with a reasonable default.
- Use `Rollback Or Fallback` for risky, user-facing, operational, or data-affecting work. For trivial changes, this can be a single sentence.
- Keep `Implementation Steps` free of final code. The steps should say what to change and where to look, not provide the finished patch.
