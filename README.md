# rapyu-codex-skills

A small collection of personal Codex skills for consultation, planning, autonomous execution and image creation.

このリポジトリは、Codex で利用するための個人用スキル集です。実装前の方針検討、実装計画書の作成、自律実行、画像の生成・編集のためのスキルを含みます。

## Skills

### consultant-mode

実装前に方針、選択肢、トレードオフを検討するための相談モードです。

主な用途:

- 「検討してください」「方針を考えて」などの相談依頼への対応
- 実装前の選択肢整理
- メリット、デメリット、推奨案の提示
- 明示的な実装依頼があるまでファイル編集や環境変更を避ける運用

### implementation-plan-writer

相談内容、決定事項、要件をもとに、実装に移せる計画書を作成するためのスキルです。

主な用途:

- 相談結果を実装計画書に変換
- 確定事項、前提、スコープ、リスク、検証方法の整理
- 別スレッドや別担当者に引き継ぎやすい形での計画化

### autonomous-workflow

`claude-auto-flow` と `claude-skills` の考え方をCodex向けに整理した、自律実行用のオーケストレータースキルです。

主な用途:

- 調査・検討・計画・実行・検証・引き渡しを、コード開発・Chrome操作・サーバー調査に適用（内部の6フェーズキーは維持）
- フェーズ別にモデルと推論強度を固定指定・自動選択・併用
- 第1段階：実際に使えるツールと対象環境を確認し、独立した調査・検証を並列化（既定は親＋子最大2つ）
- Chromeのタブだけでなくアカウント・DB・ポートなどの共有対象も管理し、競合する変更は順番に実行
- 第2段階：Codex app-serverで実行設定を確認し、証跡・工程間の引き継ぎ・限定的な再開を管理（AI工程は逐次実行・Git専用、設定済み検証コマンドのみ並列化可能）
- レビューで検証結果・差分・未追跡ファイルの機密情報を確認し、依頼された場合のみプッシュ

設定は `autonomous-workflow/config/model-policy.json`、厳密実行の手順と制約は [execution.md](autonomous-workflow/references/execution.md) を参照してください。

通常モードの具体的な運用は [並列処理](autonomous-workflow/references/parallel-execution.md)、[ブラウザー操作](autonomous-workflow/references/browser-operations.md)、[サーバー操作](autonomous-workflow/references/server-operations.md)、[検証](autonomous-workflow/references/verification.md) を参照してください。スキルを配置するだけでChromeやサーバーへ接続されるわけではなく、利用時に接続・権限を確認します。厳密ランナーには並列スケジューラーやブラウザーログインの引き継ぎ機能はありません。

このスキルは [codex-autonomous-workflow](https://github.com/rapyutapazoo-design/codex-autonomous-workflow) にも同じ内容を置いています。更新はこのリポジトリで行い、そちらへ反映してください。

### adaptive-image-director

画像の要件を整理して、ラスター画像の生成・編集、または生成用プロンプトの作成を行うスキルです。

主な用途:

- 画像の新規生成、既存画像の編集、再利用できるプロンプトの作成
- 結果が大きく変わる不明点だけを確認し、それ以外は妥当な既定値で進行
- スライド全体として貼れる16:9の一枚画像の作成（PowerPointなどの編集可能なファイルは対象外）

プラグイン形式のコピーを `plugins/adaptive-image-director/` に置いています。`SKILL.md` を更新するときは両方に反映してください。

### kintone-portal-cover

マンション住民向け kintone ポータルの、季節・行事のカバー画像を生成・編集するスキルです。

主な用途:

- 1920×128px の PNG（5MB以下）のカバー画像の作成
- 左側約40%をポータル名の余白にした構図の調整
- 見切れた画像の補完と、納品前の寸法・見た目の確認

## Repository Structure

```text
consultant-mode/
  SKILL.md
  agents/openai.yaml

implementation-plan-writer/
  SKILL.md
  agents/openai.yaml
  references/implementation-plan-template.md

autonomous-workflow/
  SKILL.md
  agents/openai.yaml
  config/model-policy.json
  references/model-routing.md
  references/phase-handoff.md
  references/execution.md
  references/question-policy.md
  references/parallel-execution.md
  references/browser-operations.md
  references/server-operations.md
  references/verification.md
  scripts/resolve_model.py
  scripts/codex_runtime.py
  scripts/run_workflow.py
  scripts/check_sensitive_diff.py
  scripts/verification.py
  tests/test_workflow.py
  tests/test_execution_features.py
  tests/test_publication.py
  tests/test_verification.py

adaptive-image-director/
  SKILL.md
  agents/openai.yaml

plugins/adaptive-image-director/
  .codex-plugin/plugin.json
  skills/adaptive-image-director/

kintone-portal-cover/
  SKILL.md
  agents/openai.yaml
  assets/autumn-reference.png
```

## Usage

Codex のスキルディレクトリに、このリポジトリ内の各スキルディレクトリを配置して利用します。

例:

```text
$CODEX_HOME/skills/consultant-mode
$CODEX_HOME/skills/implementation-plan-writer
$CODEX_HOME/skills/autonomous-workflow
$CODEX_HOME/skills/adaptive-image-director
$CODEX_HOME/skills/kintone-portal-cover
```

Codex からは、スキル名を明示して呼び出すか、各スキルの説明に合う依頼を行うことで利用できます。

## Notes

- これらのスキルは個人ワークフロー向けに作成されています。
- 利用環境や Codex のスキル読み込み仕様に応じて、配置先や呼び出し方は調整してください。
- 公開前に秘密情報が含まれていないことを確認しています。

## License

Licensed under the [Apache License 2.0](./LICENSE). You may use, modify, redistribute and use it commercially. When you redistribute or publish it, include `LICENSE` and keep the attribution in [`NOTICE`](./NOTICE) (author name and repository URL).
