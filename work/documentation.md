# pstack 開発と検証

[計画](plans.md) ・ [要求](prompt.md) ・ [実装規約](implement.md) ・ [フェーズ0](../README.md)

## Linux 安定版の追加確認

[Codex CLI 0.179.0 の結果、証跡と再現手順](stable-cli.md) を追加。2026-12-18 UTC、同じ配布 tree で実 CLI の登録・解除と固定応答303回を確認。0.172.0-alpha.2 と比較すると、正式名の引用も本文が添付される点は同じで、初期一覧の説明は既定で省略されるようになった。以下の372回は当初の CLI での結果。追加試験は外部推論や既存設定の変更を伴わない。

## 最終版と追試先

[利用者向けの配布枝](https://github.com/HirotakaOKA/pstack-codex-port/tree/codex) ・ [試験結果](verification.md) ・ [再レビュー](review.md) ・ [明示・引用・再開の証跡](invocation.md) ・ [機械可読の照合記録](release.json)

|対象|確認した値|
|---|---|
|配布枝 `codex`|[246b7554218a275e6c0cf0053188dc85872c5692](https://github.com/HirotakaOKA/pstack-codex-port/commit/246b7554218a275e6c0cf0053188dc85872c5692)|
|試験した `codex-work`|[0da5e5b55415e5a037ce8d8db6fab72e11742674](https://github.com/HirotakaOKA/pstack-codex-port/commit/0da5e5b55415e5a037ce8d8db6fab72e11742674)|
|両者に共通の配布 tree|`ecfad48d64d0edac9a55a9591c996200c1680b34`|
|SHA256SUMS 自体の SHA-256|`624ec423c6c053f84ce0f1a8503eb859e40374b0ccadad94d579ffb44b3c3b2f`|
|変更していない `main`|[aee4263ca643e629b18924763220794a7e268439](https://github.com/HirotakaOKA/pstack-codex-port/commit/aee4263ca643e629b18924763220794a7e268439)|

2026-12-18 UTC、GitHub の Private と既定枝 main を確認。直接の配布元は `codex` の先端、開発と検証は `codex-work` の `work/`。配布コミットの親は main の固定版で、配布した先端の中に計画、レビュー、元リポジトリ一式は含めていない。元の履歴を取得しない手順は配布ガイドの浅い clone を使う。テストした作業 SHA より後に加えるのは作業記録だけである。

- 全件照合は GitHub API の再帰ツリーで実施。省略のない作業側1,287項目と製品側452項目で path、mode、Git オブジェクト ID を照合した。製品は292ファイル、うち実行属性付き8件。元の `README.md`、`docs`、`provenance`、`upstream` は main と同一。元の 643 ファイルすべての SHA-256 と実行属性を照合した。
- 配布 SHA を指定して README、marketplace、SHA256SUMS、確認用コマンド、poteto-mode、LICENSE の6ファイルも再取得し、手元のバイト列と比較した。試験は隔離したローカル Git で作った浅い clone と、この配布 tree に一致する作業コピーを使用。本人の資格情報での GitHub clone は行っていない。
- 全回帰で Python 48件、Node 9件が成功。Linux の8入口で共通処理と20件の結果が一致し、Node 不足時は8件とも127。実 CLI の一時登録・再登録、拒否と復旧、模擬次版への更新、無効化・再有効化、解除が成功した。配布後も再度、一時ホームで CLI の全60件のキャッシュと `pstack.sh show` の結果を照合し、解除した。
- 同じ試験回でループバックの `codex exec` を372回使用した。入口と役の確認12、単独明示と自然文190、説明3条件と対照44、引用69、手順例48、再開9。推論や利用者との対話を行った回数ではない。実際のサービスや UI を含む完了条件には [未確認事項](verification.md) が残る。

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

## M7 導入と配布の完成候補

M6 `00fa6481c62a420ebb56f30d088ab73e634468ec` の後に利用ガイド 10 章と取得・導入・更新・解除の入口を整えた。導入は Codex のローカル marketplace と CLI が担当し、独自の環境書換え処理は置いていない。`pstack` の OS 別入口は確認、一覧、説明だけ。`files.txt` は 291 件の固定リストで mode も含む。原著の挿絵 6 枚とログのひな型を照合し、導入物に開発記録や別の原本を同梱しない。出力した配布 tree は `20a57372a5a66ad4ffdefbf538806b23c2f0d3ec`。

- 実 CLI 0.172.0-alpha.2 が明示呼出し時に長い SKILL.md を途中で切ることを発見。poteto-mode の原則一覧、poteto-help の一覧、statechart の詳細を参照先へ分け、入口は 7,600 バイト以下に保つ。この値は当環境での回帰検査用でホスト共通の仕様とは扱わない。全 60 件の実プロンプトで本文の末尾まで照合した。
- 使い捨ての HOME と CODEX_HOME、空のプロジェクトで app-server の skills/list と CLI を実走。実体、説明、qualified name、版、キャッシュ、導入・再導入・無効化・仮の次版・解除と既存設定保全を確認。同じ `teach` と `pstack:teach` が並び、別のパスの同名 marketplace は拒否された。未登録の 2 役は候補に現れず、明示的に置いた場合だけ CLI の委任先候補に現れた。子の起動と実際の推論は行っていない。
- `exec` には隔離したループバックの固定応答を使い、課金、外部 API、実サービスの接続、モデル判断を伴わない。`--sandbox read-only` を維持。ホストの共通 daemon ディレクトリを CLI が使えないため、空の検査プロジェクトで `project_doc_max_bytes=0` とし、AGENTS.md の読み合わせは未確認。[該当版の daemon 実装](https://github.com/openai/codex/blob/rust-v0.172.0-alpha.2/codex-rs/uds/src/daemon_directory.rs) を参照。実ユーザーの設定・認証は使用せず、テストで収集した要求本文も保存しない。
- 28 Python、5 Node 試験成功。Linux sh の 8 入口を 20 ケースで Node と比較し、Node 不足時は 8 入口で 127。接続可能な計算機は Linux 1 台。主枝の Push に対する Actions 実行 0、管理下ツリーに workflow ファイルなし。コネクタの一般 fetch では Actions 定義一覧を取得できないため、専用の実行照会と tree を使用。新しい外部 CI は有効化しなかった。Windows の比較用試験は同じ `platform_checks.py` から動く。ネイティブ Windows、Desktop、Cloud、Cursor の実走を推定しない。
- さらに `native_cli.py --matrix` では、60 件の適用例と反例、拡張子混在、Benny 名、設定拒否、離脱を含む自然文 130 件、明示呼出し 60 件を別々の新規プロセスで観察した。自然文では setup-pstack だけが候補で本文の自動添付は 0、明示時は 60 件すべて所定パスと全文が一致。実モデルが同じ判断をするかは未検証。

## M8　完成候補を崩す検証

[M7 への反例と修正](review.md) を重大度順に記録。PR の誤成功と期限、Benny の承認境界、モデルと予算、記録と作業コピー保護を修正し、該当モジュールを再試験した。追加の指定に従い [明示と暗黙の違い](invocation.md) を T03 で確認した。実際のプラグイン経路、3設定、反転した対照、ファイルのアクセスと添付の違いを記録。全体の再試験と配布照合は個々の反例対処後に行う。

## 検証箇所と変更の履歴

[38項目・23試験の結果と再検査方法](verification.md) ・ [入力の比較と再開](invocation.md) ・ [反例と修正](review.md)

|単位|変更|作業枝のコミット|
|---|---|---|
|M0|事前計画|[bdd71ee4a87405ba2b3c17d6d7e92943ab0f8db5](https://github.com/HirotakaOKA/pstack-codex-port/commit/bdd71ee4a87405ba2b3c17d6d7e92943ab0f8db5)|
|M1|プラグインと選択制御|[8989a7540cab8f4c866f6fc835f063bda78fe524](https://github.com/HirotakaOKA/pstack-codex-port/commit/8989a7540cab8f4c866f6fc835f063bda78fe524)|
|M2|モード・委任・予算|[a28f2d0b46e33d67dccc15ae277ae82d928f5bdd](https://github.com/HirotakaOKA/pstack-codex-port/commit/a28f2d0b46e33d67dccc15ae277ae82d928f5bdd)|
|M3|作業と原則、Benny|[6ee112b297927fdf5623945a5e78701266bb5771](https://github.com/HirotakaOKA/pstack-codex-port/commit/6ee112b297927fdf5623945a5e78701266bb5771)|
|M4|判断ログ・履歴・作業コピー|[1397489ce25695e429c59ded74696fb2720401e4](https://github.com/HirotakaOKA/pstack-codex-port/commit/1397489ce25695e429c59ded74696fb2720401e4)|
|M5|PR の観測|[0fc085153afb1d1939a389aae0de15fe9edf2c3f](https://github.com/HirotakaOKA/pstack-codex-port/commit/0fc085153afb1d1939a389aae0de15fe9edf2c3f)|
|M6|形式検証|[00fa6481c62a420ebb56f30d088ab73e634468ec](https://github.com/HirotakaOKA/pstack-codex-port/commit/00fa6481c62a420ebb56f30d088ab73e634468ec)|
|M7|利用ガイドと統合候補|[e71d8033751ef0acdc3beace5fb9b118a0cc1c3e](https://github.com/HirotakaOKA/pstack-codex-port/commit/e71d8033751ef0acdc3beace5fb9b118a0cc1c3e)|
|M8.1|PR の根拠と期限|[f9e7825808b6dfe3eb642a386bcc7f0c79deb816](https://github.com/HirotakaOKA/pstack-codex-port/commit/f9e7825808b6dfe3eb642a386bcc7f0c79deb816)|
|M8.2|Benny の承認と重複|[dcbfcfbdf54006f2e6505c05836893354b48a79f](https://github.com/HirotakaOKA/pstack-codex-port/commit/dcbfcfbdf54006f2e6505c05836893354b48a79f)|
|M8.3|席別の予算と審査|[c1e16448883a7ca9af9c4d34a1d1b57a1a3aed81](https://github.com/HirotakaOKA/pstack-codex-port/commit/c1e16448883a7ca9af9c4d34a1d1b57a1a3aed81)|
|M8.4|追記と保留条件|[7508d6e415acc505c534aa441a9c3abb4943f1cf](https://github.com/HirotakaOKA/pstack-codex-port/commit/7508d6e415acc505c534aa441a9c3abb4943f1cf)|
|M8.5|候補表示と読み取り証跡|[5c73ede63ce2df5225ec9bdc903f058407f463d7](https://github.com/HirotakaOKA/pstack-codex-port/commit/5c73ede63ce2df5225ec9bdc903f058407f463d7)|
|M8.6|表示用コードと出力保護|[342b29cb43b45f5e3a4e0d58847d26a68e02645f](https://github.com/HirotakaOKA/pstack-codex-port/commit/342b29cb43b45f5e3a4e0d58847d26a68e02645f)|
|M8.7|導入失敗と独立した照合先|[77fb8658277180567b9d336e7eafcecb75bc0538](https://github.com/HirotakaOKA/pstack-codex-port/commit/77fb8658277180567b9d336e7eafcecb75bc0538)|
|M8.8|原則、参照と編集の範囲|[aa2dfdce0826346ca790a39d84725aeb5d273cd1](https://github.com/HirotakaOKA/pstack-codex-port/commit/aa2dfdce0826346ca790a39d84725aeb5d273cd1)|
|M8.9|引用と否定、手順境界|[380f91ae7c146a51861d783e86291635af22e22c](https://github.com/HirotakaOKA/pstack-codex-port/commit/380f91ae7c146a51861d783e86291635af22e22c)|
|M8.10|再開時に残る旧版|[aa93a348be025dd415d23f342f127016a5807f02](https://github.com/HirotakaOKA/pstack-codex-port/commit/aa93a348be025dd415d23f342f127016a5807f02)|
|M8.11|ツール探索と保留|[59db81fc072818dbf2085188c23259515bab948f](https://github.com/HirotakaOKA/pstack-codex-port/commit/59db81fc072818dbf2085188c23259515bab948f)|

## 統合後の再検査対象

M8.11 の配布 tree `ecfad48d64d0edac9a55a9591c996200c1680b34`。`files.txt` は292件、`SHA256SUMS` はそれ自身を除いた291件。原本のコミット表示、版、ハッシュを取り違えた負例も追加した。62スクリプトの検査では53件の TypeScript を Node の組込み機能で型消去した上で構文を確認し、112件のローカル参照先と8組の呼出し先を照合。型検査や Windows 実行を意味しない。作業側に限り `stripTypeScriptTypes` の実験的 API の警告が出る。
