# rapyu-codex-skills

A small collection of personal Codex skills for consultation and implementation planning.

このリポジトリは、Codex で利用するための個人用スキル集です。実装前の方針検討や、合意した内容を実装計画書に落とし込むためのスキルを含みます。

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

## Repository Structure

```text
consultant-mode/
  SKILL.md
  agents/openai.yaml

implementation-plan-writer/
  SKILL.md
  agents/openai.yaml
  references/implementation-plan-template.md
```

## Usage

Codex のスキルディレクトリに、このリポジトリ内の各スキルディレクトリを配置して利用します。

例:

```text
$CODEX_HOME/skills/consultant-mode
$CODEX_HOME/skills/implementation-plan-writer
```

Codex からは、スキル名を明示して呼び出すか、各スキルの説明に合う依頼を行うことで利用できます。

## Notes

- これらのスキルは個人ワークフロー向けに作成されています。
- 利用環境や Codex のスキル読み込み仕様に応じて、配置先や呼び出し方は調整してください。
- 公開前に秘密情報が含まれていないことを確認しています。

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
