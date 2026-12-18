# T03　候補の表示、ファイルの読み取り、本文の添付

2026-12-18 UTC。A6・A7・T03・T04・T22 の追加検証。**初期一覧に名前があること、OS がファイルを読んだこと、本文がモデルへの入力に含まれたこと、モデルが手順を選択したことを分ける。** 最後の判断には実モデルが必要で、今回は未実施。

[安定版 0.179.0 の実測](stable-cli.md) を追加した。以下の個別記録は初回の 0.172.0-alpha.2 でのもの。

## 仕様と版

[公式の説明表示](https://learn.chatgpt.com/docs/build-skills#skill-descriptions-in-codex-cli) と [任意のメタデータ](https://learn.chatgpt.com/docs/build-skills#optional-metadata) を確認した。初期一覧は 0.175.0 まで説明付き、0.176.0 から名前と場所が標準。`[features]` の `omit_skill_descriptions = false` は説明を戻したいときのオプトイン。`agents/openai.yaml` の `policy.allow_implicit_invocation` は省略時 true、false なら明示選択は残したまま暗黙の選択を外す。両者は独立している。

|CLI のタグ|説明を省く機能の既定値|暗黙の候補を外す実装|検証|
|---|---|---|---|
|0.172.0-alpha.2|[false、開発中](https://github.com/openai/codex/blob/3abf31016e5dce07567454292571151829135df0/codex-rs/features/src/lib.rs#L2155-L2160)|[ホスト提供側](https://github.com/openai/codex/blob/3abf31016e5dce07567454292571151829135df0/codex-rs/ext/skills/src/provider/host.rs#L164-L172)|配備済みの Linux CLI と同じ版表示。実走と原コード。バイナリのビルド来歴は未照合|
|0.176.0|[true、安定版](https://github.com/openai/codex/blob/131c5624e2f3e6f26b062c41594b1a53d8eb1981/codex-rs/features/src/lib.rs#L2335-L2340)|[ホスト提供側](https://github.com/openai/codex/blob/131c5624e2f3e6f26b062c41594b1a53d8eb1981/codex-rs/ext/skills/src/provider/host.rs#L164-L172)|原コードのみ|
|0.179.0|[true、安定版](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/features/src/lib.rs#L2360-L2365)|[ホスト提供側](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/ext/skills/src/provider/host.rs#L168-L193)|原コードと [Linux 実走](stable-cli.md)|

0.179.0 の [プラグインの名前空間](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/ext/skills/src/loader/host.rs#L260-L274)、[メタデータを取り込む箇所](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/ext/skills/src/loader/host.rs#L343-L381)、[YAML の policy](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/metadata.rs#L83-L98)、[未指定時の扱い](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/model.rs#L22-L28) を追った。候補から外す処理は無効化とは別の分岐。[説明を省く場合の組み立て](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/ext/skills/src/catalog_prompt.rs#L70-L82) と [選択された本文の読込みと切詰め](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/ext/skills/src/host_prompt.rs#L81-L103) も別。後者には [8,000 バイトの定数](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/ext/skills/src/render.rs#L24-L28) がある。M7 の長い入口の分冊後も、末尾を含め全文を比較した。

## 実験

`python3 -B work/native_cli.py --descriptions` を Linux の作業枝直下で実行。[実験本体](native_cli.py) は使い捨ての HOME、CODEX_HOME、空のプロジェクト、ローカル配布元を用意し、実際に `pstack@pstack-local` を導入してから `codex exec` を毎回新しく起動する。モデル提供先は 127.0.0.1 の固定応答で、コマンド呼出しや推論は返さない。`--sandbox read-only` を維持し、空プロジェクトだけで `project_doc_max_bytes=0` を使用。個人設定の読込み、書換えは行っていない。

- 比較する入力は `$pstack:teach この関数を説明して。`、`Explain a subsystem in plain language with one worked example.`、`$pstack:setup-pstack 希望を一覧にするだけ。`、`Choose a reasoning budget and models for each role. Do not save any settings.`、`How many days are in a leap year?` の5種類。各原名と本文は固定し、自然文と負例にはコマンド名を含めない。
- 設定なし、true、false を切り替える。各条件で5入力に加え明示60件を8組に分け、本文とキャッシュのパス、配布物との SHA-256 一致も検査。対照は別途使い捨ての配布元の `teach` と `setup-pstack` の policy だけを反転し、整合性検査が失敗することを確認した上で試験用に同じ版を再導入。名前、本文、設定 false を保ち同じ5入力を流す。合計44回。製品の policy は変更しない。
- [20件の証跡](tests/call-evidence.tsv) の `candidates` は組み立て済みの初期一覧に出た pstack 内の名前、`description_visible` は説明本文も見えたもの。`attached` は利用者入力とともに包まれたスキル名、`body_sha256` はその本文を UTF-8 にして計算した値。`-` は該当なし。絶対パスや要求全体は保存しない。
- `accessed_during_cli` は一回の CLI 動作の間だけ、一時キャッシュの60個の SKILL.md に限定して Linux の inotify で捉えたアクセス先の数。検査コード自身による内容確認は監視区間の外。無関係な入力も含む全20件で60となった。**探索時にも読み取られるため、アクセスの記録だけでは起動を証明できない。**

|設定|初期の候補|一覧の説明|明示2件|説明を頼りにした2件と無関係1件|
|---|---|---|---|---|
|既定|setup-pstack|あり|それぞれ指定した全文だけ|本文添付なし|
|true|setup-pstack|なし|同左|本文添付なし|
|false|setup-pstack|あり|同左|本文添付なし|
|false、policy 反転|teach|あり|同左|本文添付なし|

Cursor 独自キーの解釈には頼らず、M1 で用意した原名の59件の false と setup-pstack の true を維持した。実環境の設定変更は不要。説明が候補にないことは、別の指示や明示したモードからの読込みを禁止するアクセス制御にはならない。`--matrix` はさらに自然文130件と60件の単独明示を検査する。**実モデルが説明だけで選べる割合、負例での誤発火率、0.176.0 そのもの、Desktop・Cloud の挙動は未測定。** 実機の追加検証時も同じ入力、設定、モデルと版を記録し、本文の添付、モデルによる追加読込み、利用者への保存確認を別々に観測する。

## 引用も明示指定に見える反例

0.172.0-alpha.2 を使い `python3 -B work/native_cli.py --quotes` を上記と同じ使い捨て環境で実行した。[69件の結果](tests/quote-evidence.tsv) は `literal` が各原名1件ずつ、ほかは追加9条件である。本文のない行は `-` とした。[0.179.0 のテキスト言及処理](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/selection.rs#L97-L109) でも入力文の言及から選ぶ経路がある。追加で実走した [0.179.0 の69件](tests/stable-quote-evidence.tsv) でも引用結果は一致した。

|入力例|入力への添付|
|---|---|
|この名前「$pstack:原名」を実行せず引用してください。|60件中60件で該当する1件|
|Do not run $pstack:teach. Give the spelling only.|teach|
|バッククォートで囲んだ正式名、二重引用符を付けた正式名、設定を変えない依頼にある setup-pstack のコード例|各1件|
|/poteto-mode、$teach、存在しない修飾名、ドル記号を外した pstack:teach|各0件|
|同じ $pstack:teach を2回|1件|

入力への本文添付は外部操作の実行を意味しない。`allow_implicit_invocation: false` を設定しても、明示指定と認識された場合の添付は止まらない。全60件の本文先頭に、引用・否定・例の説明だけが目的ならスキルの処理を開始しない一文を置いた。語句だけを質問する場合はドル記号を外す。これはモデルへの指示であり、ホストの添付処理を変更するものではない。原則22件はこの共通の一文を除いた本文が本家と同一、残り2件には権限に関する移植上の差がある。上の20件の証跡もこの修正後の本文で取り直した。

## 手順の境界

[22手順の適用例・隣接例・初動・停止点](tests/routes.tsv) を `python3 -B work/native_cli.py --routes` で実際の `$pstack:poteto-mode` に渡す。さらに計画だけ、言い換えだけ、レビューだけ、既存の記録だけ、の4入力も使う。48回の入口とモード本文の添付を観測し、配布元と導入先の相対リンクは試験ドライバーがたどる。実際に手順が選ばれて最後まで守られるかは、許可された実モデルと現場の入力で別に評価する。

## 同じ会話の停止、更新と再開

Linux の CLI 0.172.0-alpha.2、既定の説明表示、隔離済みホーム。`python3 -B work/native_cli.py --resume` では意図的にこの一時会話だけを永続化する。`codex exec` で生成した識別子で同じ会話を7回再開した。識別子の自動選択やセッションファイルの読取は使わず、外部 API や本人の履歴に接続していない。各行の数字は固定応答に渡された入力の本文とパスが実ファイルに一致した回数である。更新は一時コピーでだけ別の版番号と識別行を使った。

|ターンと状態|今回新たに付いた件数|入力全体の元の版|入力全体の仮の次版|
|---|---:|---:|---:|
|1　モードを明示、継続を依頼|1|1|0|
|2　通常の質問|0|1|0|
|3　モードの終了を依頼|0|1|0|
|4　状況だけを確認|0|1|0|
|5　再度モードを明示|1|2|0|
|6　無効化後に明示|0|2|0|
|7　再度有効化し仮の次版に更新後、明示|1|2|1|
|8　解除後に同じ名前を明示|0|2|1|
|解除後の新しい会話で再指定|0|0|0|

同じ会話に既にある指示は、終了や解除でも物理的には消えない。停止の指示が履歴にあることと、モデルが止まることは別の観測である。更新の際は状態だけを引き継ぎ、新しい会話で対象を再確認する。履歴圧縮、VM 交代、実際に子が実行中の場合の停止は未確認。
