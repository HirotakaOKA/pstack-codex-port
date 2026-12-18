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

## M3 作業スキルと周辺手順

M2 `a28f2d0b46e33d67dccc15ae277ae82d928f5bdd` に続き 60 件と参照、Benny 3 件の独立パックを照合。`tests/cases.tsv` に各項目の適用例と反例を用意。T22 は項目集合、22 原則本文の逐語一致、2 原則の権限補足、手順番号とリンクの検査まで。正負例に対する実モデルの回答品質は未測定。T04・T09・T19・T21 は指示構造の検査。T18 は合成入力の重複・誤送信・権限・補償・既存修正・期限・ドラフト可否を Node で実行。実際の投稿・Bot 受信・起票なし。累積 14 試験成功。

通信を制限した使い捨てホームで CLI 0.172.0-alpha.2 の導入・一覧・解除と app-server `skills/list` の予備確認を実施。pstack 60 件が `pstack:<元名>`、出典 `pstack@pstack-local` で読めた。応答には暗黙起動ポリシーの値が含まれない。M7 で実際の配布 tree 上で再検査する。履歴・記録・PR・形式検証の補助は順に M4〜6 で揃える。

## M4 ローカル補助

M3 `6ee112b297927fdf5623945a5e78701266bb5771` に続き、判断記録、7 日を既定とした履歴の抽出、Git 作業コピーの監査を Node の標準機能で実装。Linux sh、PowerShell、CMD は同じ処理へ引数を渡す。ログは UTC と 5 セル。Hillclimb の 9 項目は試行番号で別表に結ぶ。監査は実際の作業コピーを NUL 区切りで読み、ローカル参照と明示した補足データだけで保持理由を出す。未知の状態を削除可と判定しない。

Linux で実際の各入口から T12 並行 16 書込、数式・改行、別ファイルとリンク拒否、T13 合成記録の UTC 範囲・他案件除外、T17 空白と日本語を含む 3 作業コピーの実 Git による確認。T23 は sh 構文・実行属性と Windows 側の終了値引継ぎ構造も調べた。累積 19 試験。プロファイルは一時領域だけを使用し、Benny・モデル計算にも OS 別入口を追加。

## M5 PR の監視と統合判断

M4 `1397489ce25695e429c59ded74696fb2720401e4` の後、MIT 原本の watch-pr のデータ型、判定、表示、GitHub 読取を基に Node の引数解析へ移植。Bun と commander の自動取得を廃止。対象の意図しない推定・通信を防ぐため、実接続には `--live` と所有者、リポジトリ、PR 番号を要求し、固定キューでは対象列と統合先も明示する。保護や承認不足、先端の変化、現在の CI の裏付け不足は READY にしない。最初と最後のレビューコメントを区別し、一般コメントは別途確認する。

`node --test work/tests/pr.test.mjs` の 5 組は実入口の無通信ヘルプ・不正引数、注入した読取と時計による T15・T16。単体、複数ページ、連結と固定 3 件、途中失敗、合成競合、循環や fork 同名、保留、期限とキュー完了が通った。実 PR への投稿・監視・統合は未実施。TypeScript は Node の組込みの型消去で読込み。標準の `node --check` は .ts の型宣言を JavaScript と解釈したため、実際の import と動作で検証。tsc は未導入。

## M6 形式検証

M5 `0fc085153afb1d1939a389aae0de15fe9edf2c3f` に続き、TLC と Lean についてコンパイラ、出力規約、説明を維持し、起動、ツール探索、停止と出力先検査を Node 向けに変更した。Lean の単独入力パスの欠落を試験で発見し修正。TermMode の本家には proof.mmd がないので、有るべきファイルの集合そのものも比較するようにした。CLI が長い本文を途中で切る実測を受け、各形式の詳細を分冊し、入口から必読にした。

T11 は実際の入口で本家の検証記録を読ませ、TLA+ 24 件と Lean 10 件の図と報告をバイト比較。Lean の facts は JSON として比較。既存・リンク出力保護、500 と 501 の報告値、異常終了、SIGINT 130 と SIGTERM 143 を Linux 上で確認した。計 24 Python、5 Node 試験成功。9 件の view 付き入力は第三者モジュールを実行しないため対象外。TLC、Lean、Lake、Pele の実行は未検証。信頼済みローカル版を明示し、自動取得や記録再生用の環境変数を製品に残していない。強制終了時のプロセス掃除と Windows の既存空フォルダへの一括配置は完全に保証できない。
