# 既存の Codex プロジェクトへ pstack を取り込む場合

以下の1〜5は pstack 本体の取り込みを依頼された場合だけ適用する。対象ルートと依頼範囲を先に確認し、[配布ガイド](distribution/README.md) の各手順を成功時のみ進める。説明やサンプルは操作の許可を与えない。

1. 対象の外にある `main` の clone を使う。信頼した SHA と `git rev-parse HEAD` を照合し、clone 直下で `node distribution/pstack.mjs verify`。対象の未コミット変更、既存設定、登録済みの同名プラグインと配布元を確認する。
2. 必須の配置は次の2か所だけ。**左の `distribution/` を除いた相対パスを保つ。** 本体の `.codex-plugin/` や LICENSE を落とさない。
   - `distribution/.agents/plugins/marketplace.json` → `<対象>/.agents/plugins/marketplace.json`
   - `distribution/plugins/pstack/` 全体 → `<対象>/plugins/pstack/`
3. いずれかの配置先が既存、名前の衝突、リンク・ジャンクション、権限不足、検証不一致があれば停止し、差分を報告する。既存の marketplace を自動結合せず、再配置や削除もしない。新規なら clone 直下で `node distribution/pstack.mjs copy-project "<対象>"` を一度だけ実行する。
4. `node distribution/pstack.mjs verify --project "<対象>"` と対象の Git 差分（未追跡・無視ファイルも含む）で確認する。部分失敗は残ったパスを報告する。コピーだけで登録・有効化済みと扱わない。
5. 登録も依頼された場合だけ、[登録手順](distribution/README.md#codex-cli-に導入する) に従って対象直下から登録し、配布元の実パス、版、enabled、installedPath の照合、新しい会話での `pstack:poteto-help` の解決を確認する。確認できなかった範囲は区別して報告する。

## 任意の範囲と禁止事項

- 専用の子エージェントは個別に依頼された場合だけ、`distribution/plugins/pstack/roles/<名前>.toml` を `<対象>/.codex/agents/<名前>.toml` に置く。同名定義やリンクがあれば停止する。
- ディレクトリを丸ごと同期しない。リポジトリ直下の `.codex/`（Luna を含む）、`knowledge/`、`upstream/`、調査・履歴・テスト資料、README、AGENTS、`.gitattributes`、検証ツール、`distribution/automations/` を移さない。プラグイン内のスキルを二重配置しない。
- ユーザー設定の変更、承認やサンドボックスの緩和、Hook・MCP・自動化の登録、外部への書き込みは取り込みの範囲外。

## 任意の manage-agent-memory を導入する場合

pstack とは独立した任意スキル。`copy-project` には含めない。スキルの導入が明示された場合だけ、[README の手順](README.md) で進める。

1. 同名のスキル、既存の配置先、リンクやジャンクションがあれば上書き・結合せず停止する。
2. `main` の clone の `.agents/skills/manage-agent-memory/` だけを `<対象>/.agents/skills/manage-agent-memory/` へ同じ構成でコピーする。5ファイルの一致と既存スキルの温存を確認する。プラグイン登録やユーザー設定の変更は不要。
3. 対象で新しいセッションを開き、`/skills` または `$` で配置したパスと `$manage-agent-memory` を確認する。呼び出しは明示時のみ。導入や動作確認を知見の記録依頼とみなさない。
