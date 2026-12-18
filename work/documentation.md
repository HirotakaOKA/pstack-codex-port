# pstack 開発と検証

[計画](plans.md) ・ [要求](prompt.md) ・ [実装規約](implement.md) ・ [フェーズ0](../README.md)

## M0 基準

2026-12-18 UTC。Private、main `aee4263ca643e629b18924763220794a7e268439`、上流 643 ファイルの `sha256sum --check ../provenance/SHA256SUMS` を upstream 内から確認。既存の配布枝・作業枝・CI 定義なし。Linux x86_64、Git 2.56.1、Python 3.12.16、Node 24.24.0、Codex CLI 0.172.0-alpha.2。pwsh、Windows、Desktop、Bun、Lean は未検出。

公式資料を同日再確認。[配布](https://developers.openai.com/plugins/build/plugins)、[選択](https://learn.chatgpt.com/docs/build-skills)、[委任](https://learn.chatgpt.com/docs/agent-configuration/subagents)、[プラグインの対象面](https://learn.chatgpt.com/docs/plugins)、[クラウド環境](https://learn.chatgpt.com/docs/environments/cloud-environments)、[変更履歴](https://learn.chatgpt.com/docs/changelog) の 0.179.0 と実行版を区別する。Desktop のローカル marketplace と Cloud で提供されたプラグインには異なる境界がある。

## M1 配布基盤

`distribution/.agents/plugins/marketplace.json` は単一のローカル源 pstack-local で、インストールは任意。`plugins/pstack/plugin.json` と旧読込用の小さな互換定義は同名・同版。原則 24 件と全 60 の選択ポリシーを先に固定した。残る作業の本文は M2 と M3 で追加するのでこの時点では配布しない。

`python3 -B work/check.py --foundation` で T01 の tree・実行属性・全件ハッシュ、T02/T03 の定義、59 件の明示限定と setup の例外を確認。`cd work` で `python3 -B -m unittest discover -s tests -v` を実行。改変・欠落・追加・改行・権限と policy 改変を含む 2 試験成功。実 CLI での読込は全件揃った後に区別して記す。

## M2 親、手順と配役

M1 `8989a7540cab8f4c866f6fc835f063bda78fe524` に続き、22 手順と選択境界、worker 初読、任意の 2 TOML、arena・swarm・interrogate、setup-pstack を追加した。プロジェクト内の選択データだけを読み、確認後に利用者が指定した場所へ保存する。`models.mjs` 自身は読取・計算・出力のみ。型と座席、3 予算、旧既定、親継承、同一ベンダー除外、設定再読、未確認時の非成功を検査した。

累積 7 試験成功。T05 は 22 手順の対応、順番、停止規則の構造確認。T06・T08 は Node による実計算と委任指示の照合。T07 は TOML の構文・指示まで。実モデル・実費・別 VM への委任や他社審査は未実走。
