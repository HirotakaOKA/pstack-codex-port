# pstack

Lauren Tan の [pstack 0.15.51](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack) を Codex 向けに移植した非公式版です。パッケージは `pstack`、版は `0.15.51-codex.1`。36 の作業スキルと 24 の原則を同じ名前で呼べます。

導入済みなら、新しい会話で次の一文を試してください。

> $pstack:poteto-mode このプロジェクトで設定を読み込む経路を調べて。入口から画面に出るまでを、根拠のファイル名と一緒に説明して。変更はしないで。

使い方を聞くなら `$pstack:poteto-help`、配役や予算を決めるなら `$pstack:setup-pstack`。作業の終点を「計画まで」「テストまで」「PR の状態確認だけ」のように添えてください。

[初めて使う](docs/guide/README.md) ・ [スキルの早見表](plugins/pstack/skills/poteto-help/skills.md) ・ [22 の進め方](plugins/pstack/skills/poteto-mode/routes.md) ・ [24 の原則](plugins/pstack/skills/poteto-mode/principles.md) ・ [利用上の境界](plugins/pstack/usage.md)

呼び出し方についてだけ質問する場合は、`pstack:teach` のようにドル記号を付けずに書いてください。引用符やコード記号の中でも CLI が本文を添付する場合があります。[名前だけを尋ねる場合の注意](docs/guide/01-setup.md) も確認できます。

## 取得と確認

利用権限のあるアカウントで、信頼できる新しいフォルダーに取得します。取得には Git、プラグインの確認と補助コマンドには Node.js を使います。Node 24 系を推奨します。Node、Git、gh、Java は確認済みのインストールを利用してください。補助処理は Git、gh、既定の Java を信頼できる PATH の絶対ディレクトリから探します。作業フォルダー自体と相対ディレクトリは候補外です。Windows ではネイティブの Node と Git を使い、WSL のパスを混ぜないでください。`codex plugin --help` で `marketplace`、`add`、`list`、`remove` が使える版を用意します。

```sh
git clone --depth 1 --single-branch --branch codex https://github.com/HirotakaOKA/pstack-codex-port.git
cd pstack-codex-port
git rev-parse HEAD
codex --version
codex plugin --help
```

配布元の SHA と一致することを先に確認します。このフォルダーは導入後も同じ場所に置いてください。信頼済みの内容を基にした照合用の入口は、設定を変更せず、通信もしません。

|操作|Linux|PowerShell|CMD|
|---|---|---|---|
|ファイルを照合|`./pstack.sh verify`|`.\pstack.ps1 verify`|`pstack.cmd verify`|
|呼び出し一覧|`./pstack.sh list`|`.\pstack.ps1 list`|`pstack.cmd list`|
|説明を読む|`./pstack.sh show poteto-mode`|`.\pstack.ps1 show poteto-mode`|`pstack.cmd show poteto-mode`|

どの OS でも `node pstack.mjs verify` が使えます。既存ポリシーで PowerShell スクリプトが制限される場合も設定を緩める必要はありません。正常時は 0、照合や入力の異常は 2、ラッパーで Node が見つからない場合は 127 です。`SHA256SUMS` は改変や混入の検知用です。取得元の真正性は Git の SHA と配布元で確認します。

## Codex CLI に導入する

各コマンドの結果を読み、成功したときだけ次へ進んでください。標準 CLI が対象の Codex プロファイルにローカルの配布元とプラグインを登録します。本体のインストールでフック、MCP、予定、外部サービス、専用の子エージェントは追加しません。確認した CLI は Linux の `0.172.0-alpha.2` です。

1. `codex plugin marketplace list --json` と `codex plugin list --marketplace pstack-local --json` を確認します。同名の配布元の `sourceType` が `local` でない場合や `source` がこの絶対パスと違う場合は停止します。別の pstack、無効にしている既存版、以前のキャッシュがあれば、所有者と目的を確かめるまで変更しません。
2. 未登録なら、この README のあるフォルダーで `codex plugin marketplace add . --json` を実行します。`marketplaceName` が `pstack-local`、`installedRoot` がこの場所であることを確認します。
3. 導入する場合だけ `codex plugin add pstack@pstack-local --json` を実行します。結果の `installedPath` を控え、`node pstack.mjs verify --cache "実際のinstalledPath"` でファイルを照合します。`plugins/pstack` は配布元なので指定できません。一致が示すのは指定した別フォルダーの内容だけです。実際の導入先と有効状態を次の手順で確認します。
4. `codex plugin list --marketplace pstack-local --json` で `pstack@pstack-local`、版、`enabled` と `source.path` を照合します。新しい会話で `$` または `/skills` から目的の pstack を選びます。候補が重なる場合はパスを見て選び、識別不能なら止めます。表示されないときは [導入の確認](docs/guide/01-setup.md) を参照してください。

## 更新と解除

**更新・無効化・解除の後は新しい会話で確認します。** 既存の会話を再開すると、以前に添付された手順は履歴に残ります。更新前後の手順が並ぶ可能性もあります。進行中の作業は先に止め、必要な状態だけを記録してください。新しい会話では現在の登録元・版・対象 SHA と未完了の操作を確認し、以前の権限や成否を推測で引き継がないでください。

- **更新**　変更のない同じ配布フォルダーで、信頼できる次の版に更新します。Git なら `git status --short` と `git pull --ff-only origin codex` を使えます。競合や手元の変更があれば止めます。新しい SHA、`verify`、配布元を再確認し、同じ `codex plugin add pstack@pstack-local --json` で導入して、キャッシュと版を再照合します。ローカル配布元に Git 用の marketplace upgrade は不要です。
- **解除**　対象と配布元を再確認し、実行中の作業を止めてから `codex plugin remove pstack@pstack-local --json` を実行します。一覧で解除を確認後、この専用配布元も不要なら `codex plugin marketplace remove pstack-local --json` を実行し、一覧を再確認します。任意で作った配役ファイル、記録やプロジェクト設定は自動で消しません。変更前の内容と比べ、本人が追加したものだけを個別に戻します。
- **途中で失敗したら**　配布元とプラグインの一覧を再読します。登録だけ済んでいれば、原因が解消したことと登録先を確認してから導入に戻れます。書込み拒否があれば停止し、権限やサンドボックスを緩めないでください。導入の成否が不明なまま削除や再登録を重ねないでください。キャッシュが異なる場合は使用を停止し、既存作業を保全します。

## 操作の違い

- 本家の `/poteto-mode` に対応する CLI の表記は `$pstack:poteto-mode`。名前空間は Codex が付けます。`setup-pstack` だけが自動選択候補です。設定の保存は選択の確認後です。ほかの 59 件は明示的に選び、モードから必要な関連手順を開きます。
- Cursor の常駐モードやルールは自動作成しません。継続する範囲を会話で指定し、「終了」で止めてください。再開時は [作業地点を照合](docs/guide/07-overnight.md) します。並列実行、使用モデル、権限分離、ブラウザー、接続、PR 操作は実際のホストと許可に依存します。
- Desktop のローカル作業では、利用可能なプラグイン画面で同じ配布元・版を確認します。Cloud は別の環境です。端末側で登録しただけでは利用を確認できません。必要な機能が提供されていないときは、資料を手動で読んだ範囲とプラグインとして動いた範囲を分けます。
- [Benny](automations/benny/README.md) はプラグインの候補外で、別途選ぶ下書き用の手順です。投稿や自動処理の登録は行いません。

原著 © 2026 Lauren Tan。[MIT ライセンス](plugins/pstack/LICENSE)。本家や Codex の提供元による公式リリースではありません。
