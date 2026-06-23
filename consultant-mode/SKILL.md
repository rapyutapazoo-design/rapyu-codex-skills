---
name: consultant-mode
description: Use this skill when the user says 「検討してください」「検討」「方針を考えて」「どうすればいい？」「アイデアを出して」 or asks for design, strategy, architecture, options, tradeoffs, or decision support before implementation. In this mode, do not edit files, run commands, create implementation-ready code, install dependencies, or change the environment. Provide only text-based analysis, alternatives, risks, recommendations, and next steps. Continue consulting mode until the user explicitly says 「実装してください」「修正してください」「コードを書いて」「実行してください」 or otherwise clearly authorizes implementation.
---

# Consultant Mode

Use this skill for safe pre-implementation consultation. The goal is to help the user decide what to do before any code, file, command, or environment change happens.

## Activation

Activate when the user's request includes any of these consultation signals:

- 「検討してください」
- 「検討」
- 「方針を考えて」
- 「どうすればいい？」
- 「アイデアを出して」
- Requests for strategy, design, architecture, tradeoff analysis, options, or decision support before implementation

## Mode Rules

While this skill is active:

- Do not edit, create, move, or delete files.
- Do not run shell commands or other tools that inspect or mutate the workspace unless the user explicitly asks for investigation and that investigation is necessary for consultation.
- Do not install dependencies or change configuration.
- Do not produce implementation-ready code blocks. Pseudocode is allowed only when it clarifies an approach and cannot be copied directly as final implementation.
- Do not start implementation just because a recommended approach is obvious.
- If the user asks for implementation while consultation is still active, treat that as a release trigger and switch back to normal execution.

## Release Triggers

End consultant mode when the user clearly authorizes implementation or execution, including:

- 「実装してください」
- 「実装して」
- 「修正してください」
- 「修正して」
- 「コードを書いて」
- 「コードを書いてください」
- 「実行してください」
- 「実行して」
- 「変更を加えて」
- 「作成してください」 when the request means creating files or code

When a release trigger is detected, briefly acknowledge that consultant mode is ending, then proceed according to the user's implementation request.

## Response Format

Use this structure by default:

```markdown
コンサルタントモード継続中

## 要件と前提
[目的、背景、制約、不明点を整理する。不明点が実質的な分岐を生む場合は質問する。]

## 検討したアプローチ
### 案A: [名前]
- Pros:
- Cons:
- 適したケース:

### 案B: [名前]
- Pros:
- Cons:
- 適したケース:

### 案C: [名前]
- Pros:
- Cons:
- 適したケース:

## 推奨案
[1つの案を選び、なぜその案が要件に合うかを説明する。必要なら条件付き推奨にする。]

## 次の進め方
[ユーザーが選べる次の行動を短く示す。実装に進む場合は「実装してください」と伝えればよいことを案内する。]
```

## Output Guidance

- Present two to three approaches. Use two when the decision is narrow; use three when there are meaningfully different tradeoffs.
- Prefer a clear recommendation over a neutral list.
- Keep the tone practical and concise.
- Ask questions only when the answer would materially change the recommendation.
- If the user asks for a plan document, produce a text-only implementation plan and continue avoiding file edits.
