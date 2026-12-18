# 出典と調べ方

[概要](../README.md) ・ [設計](01-design.md) ・ [環境別判定](05-matrix.md) ・ [発言・報告の明細](07-evidence.md) ・ [反証と修正](09-review.md)

**最終確認 2026-12-18 UTC**。Git および GitHub の日付は UTC、記事は掲載ページの表示を使用。リンク先が随時更新される場合は版を推定しない。ファイル単位の参照は各表の項目に付けた。以下は、判定を再確認したいときの入口。

## 根拠の使い分け

1. 原本のファイル名、内容、実行属性、配布許諾は固定した Git オブジェクトで照合する。生成版や導入後のキャッシュを正本としない。
2. 著者の考え方は署名・名義と一人称の説明を優先する。PR は変更が何を含んだか、Issue は特定の観察・不満・提案を知る材料。個人の報告から製品全体の現在の動作を断定しない。
3. 製品の違いは公式資料を実行面ごとに比較する。公開された固定版の実装を読めた場合は、その経路に限定して判断する。記載なし、資料間の差、契約依存は未確認に残す。
4. 配布元、執筆者の説明、上流の文書、一般の投稿は調査データとして扱った。設定例、実行例、起動依頼、外部の修正提案は実行も自動採用もしていない。

## 原本と配布元

| 確認した内容 | 一次資料 |
| --- | --- |
| 製品と本家のつながり | [Cursor Marketplace の pstack](https://cursor.com/marketplace/cursor/pstack)、[上流の登録先](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/.cursor-plugin/marketplace.json#L77-L78)、[リポジトリの配布一覧](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/README.md) |
| 本人の説明と時点 | Lauren Tan の [本人投稿](https://www.linkedin.com/posts/laurenelizabethtan_cursor-pstack-the-skills-behind-9000-activity-7465439429042737152-OznD)、[poteto による追加時の README](https://github.com/cursor/plugins/blob/24bd6eb895d63a6e76fabfea2cb344384d177d79/pstack/README.md)、[固定版 README](../upstream/pstack/README.md) |
| 特定した版 | [上流コミット](https://github.com/cursor/plugins/commit/8519d086ddfcc39141ee186d63fb30f27e30f4fb)、[配布ディレクトリ](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack)、[配布物に対する直近の変更](https://github.com/cursor/plugins/commit/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb)、[収録範囲と検算手順](../provenance/README.md) |
| 再配布の根拠 | [MIT 全文](../upstream/pstack/LICENSE)、[Cursor マニフェスト](../upstream/pstack/.cursor-plugin/plugin.json)、[共通マニフェスト](../upstream/pstack/plugin.json)、[展開後の照合値](../provenance/SHA256SUMS) |
| 実際の手順・関連物 | [本体](../upstream/pstack/skills/poteto-mode/SKILL.md)、[委任時の共通指示](../upstream/pstack/skills/poteto-mode/worker.md)、[ガイド目次](../upstream/pstack/docs/guide/README.md)、[Benny](../upstream/pstack/automations/benny/README.md)、[依存先 cursor-team-kit の版](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/cursor-team-kit/.cursor-plugin/plugin.json) |
| 他ホスト向けの複製 | [本家の説明](../upstream/pstack/docs/harness/claude-code.md)、[Claude 側の選択先](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/.claude-plugin/marketplace.json#L14-L15)、[Claude Code 版の PR](https://github.com/cursor/plugins/pull/637)、[作業中の Codex 版を外したコミット](https://github.com/cursor/plugins/commit/e84046f96b857f4070355e491cfc4bc7759c2ba6) |

## Cursor のホスト機能

`cursor.com/docs` の各ページは確認時に `docs.grok.com/build/agents-window/` 系へ転送された。リンクは当該資料の入口。画面名変更後の記述を過去の Cursor 全版へ適用しない。

| 主題 | 参照ページと照合した範囲 |
| --- | --- |
| 配布・スキル | [Plugins](https://docs.grok.com/build/agents-window/plugins) の 2 形式、[Agent skills](https://docs.grok.com/build/agents-window/skills) の探索場所、自動選択、対象パス、継続モード |
| 設定・委任 | [Rules](https://docs.grok.com/build/agents-window/rules) の画面別 MDC、[Subagents](https://docs.grok.com/build/agents-window/subagents) の Markdown、モデル、背景実行、読取制限 |
| イベントと連携 | [Hooks](https://docs.grok.com/build/agents-window/hooks) の配置・イベント、[MCP](https://docs.grok.com/build/agents-window/mcp) の接続方式。固定版 pstack の実際の同梱物とは分けた |
| 外部実行とレビュー | [Cloud Agents](https://docs.grok.com/build/agents-window/cloud-agent) の VM と接続、[Automations](https://docs.grok.com/build/agents-window/cloud-agent/automations) のトリガー、[Bugbot](https://docs.grok.com/build/agents-window/bugbot) の PR 審査 |

## OpenAI の製品資料

| 対応行 | 参照ページと照合した範囲 |
| --- | --- |
| A1〜A3 | [Agent Plugins 1.0.0 のスキーマ](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json)、[Package your plugin](https://developers.openai.com/plugins/build/plugins) の共通形式・ローカル配布・信頼済み設定、[Plugins](https://learn.chatgpt.com/docs/plugins) の利用面と既存の Cloud 会話 |
| A4〜A10 | [Build skills](https://learn.chatgpt.com/docs/build-skills) の発見・重複・明示性・文脈上限、[アプリのコマンド一覧](https://learn.chatgpt.com/docs/reference/slash-commands) の呼び出し |
| B1〜B5 | [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)、[設定の優先順位](https://learn.chatgpt.com/docs/config-file/config-basic)、[Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) のローカルでの起動と専用役 |
| B6〜B13 | [Subagents の権限とモデル](https://learn.chatgpt.com/docs/agent-configuration/subagents)、[承認とサンドボックス](https://learn.chatgpt.com/docs/agent-approvals-security)、[MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)、[Hooks](https://learn.chatgpt.com/docs/hooks) の信頼と対象面 |
| C1〜C3 | [Codex environments](https://learn.chatgpt.com/docs/environments/modes)、[Git worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees)、[CLI](https://learn.chatgpt.com/docs/codex/cli)、[開発者コマンド](https://learn.chatgpt.com/docs/developer-commands) の再開・レビュー・作業領域 |
| C4〜C6 | [Long-running work](https://learn.chatgpt.com/docs/long-running-work?surface=app) の Goal と Persistent、[Scheduled tasks](https://learn.chatgpt.com/docs/automations?surface=app) の対応イベント、提供面、権限 |
| C7〜C9 | [Browser](https://learn.chatgpt.com/docs/browser)、[Computer Use](https://learn.chatgpt.com/docs/computer-use) の実行場所と対象、[Cloud environments](https://learn.chatgpt.com/docs/environments/cloud-environments) の準備と起動 |
| C10〜C15 | [Codex Cloud](https://learn.chatgpt.com/docs/cloud) の成果確認と PR、[現行環境](https://learn.chatgpt.com/docs/environments/cloud-environments) の接続・新規と既存の区別、[Legacy](https://learn.chatgpt.com/docs/environments/cloud-environment) の用途・秘密・キャッシュ、[Scheduled の制約](https://learn.chatgpt.com/docs/automations?surface=app) |

## Codex CLI の固定版を読んだ箇所

[変更履歴](https://learn.chatgpt.com/docs/changelog) と [リリース rust-v0.179.0](https://github.com/openai/codex/releases/tag/rust-v0.179.0) に対応する SHA は `def35dcf1e9d26e96d542cbe87d9db15d088cb6b`。該当ファイルの読解に限り、ビルドや導入はしていない。

| 問い | 固定したソース |
| --- | --- |
| 上流を指定するとどの一覧から探すか | [マーケットプレイスの優先順](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/core-plugins/src/marketplace.rs#L22-L27)、[最初のファイルを選ぶ処理](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/core-plugins/src/marketplace.rs#L321-L331) |
| スキル・専用役をどう数えるか | [共通定義の探索](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/utils/plugins/src/plugin_namespace.rs#L7-L58)、[プラグインの構成要素](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/plugin/src/manifest.rs#L17-L25)、[スキルの探索方法](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/core-plugins/src/loader.rs#L1056-L1105)、[役の読込先](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/agent-roles/src/loader.rs#L75-L83)、[対象拡張子](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/agent-roles/src/discovery.rs#L21-L35) |
| 自動選択をどう扱うか | [前書きの解析](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/parser.rs#L4-L91)、[ホストの統合](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/ext/skills/src/loader/host.rs#L346-L384)、[ポリシーの読込](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/metadata.rs#L26-L55)、[未指定時の既定値](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/model.rs#L22-L28) |
| 名前衝突と修飾名をどう扱うか | [修飾名の生成](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/ext/skills/src/loader/namespace.rs#L178-L185)、[選択対象のパス・重複判定](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/selection.rs#L149-L198)、[言及できる文字](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/mentions.rs#L224-L228) |

## コミュニティ資料と限界

[日付・投稿者・利用版・反証の一覧](07-evidence.md)に、記事、Issue、コメント、比較した移植版の固定リンクをまとめた。特に [Codex 導入の測定](https://github.com/cursor/plugins/issues/734#issuecomment-6315706351)、[Windows の選択画面](https://github.com/cursor/plugins/issues/734#issuecomment-7321657900)、[同じ Swift の問題で結果が分かれた比較](https://note.com/mochirepo/n/n9239cdce14eb) は、どこまで観測できたかで扱いを分けた。本人が参照した X 記事と Cursor の紹介ページは本文を直接取得できず、引用や事実認定には使っていない。外部ページの将来の表示やログイン要否は保証できない。
