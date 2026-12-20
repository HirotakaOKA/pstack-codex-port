# pstack

Lauren Tan の [pstack 0.15.51](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack) を Codex 向けに移植した非公式版です。パッケージは `pstack`、版は `0.15.51-codex.1`。36 の作業スキルと 24 の原則を同じ名前で呼べます。

導入済みなら、新しい会話で次の一文を試してください。

> $pstack:poteto-mode このプロジェクトで設定を読み込む経路を調べて。入口から画面に出るまでを、根拠のファイル名と一緒に説明して。変更はしないで。

使い方を聞くなら `$pstack:poteto-help`、配役や予算を決めるなら `$pstack:setup-pstack`。作業の終点を「計画まで」「テストまで」「PR の状態確認だけ」のように添えてください。

[初めて使う](docs/guide/README.md) ・ [スキルの早見表](plugins/pstack/skills/poteto-help/skills.md) ・ [22 の進め方](plugins/pstack/skills/poteto-mode/routes.md) ・ [24 の原則](plugins/pstack/skills/poteto-mode/principles.md) ・ [利用上の境界](plugins/pstack/usage.md)

呼び出し方についてだけ質問する場合は、`pstack:teach` のようにドル記号を付けずに書いてください。引用符やコード記号の中でも CLI が本文を添付する場合があります。[名前だけを尋ねる場合の注意](docs/guide/01-setup.md) も確認できます。

## 取得と確認

配布元は `main` の `distribution/` です。Linux と Windows のいずれも Git、Node.js（24 系を推奨）、`codex plugin --help` に `marketplace`、`add`、`list`、`remove` がある Codex CLI を使います。Windows ではネイティブの Node と Git を使い、WSL のパスを混ぜないでください。補助処理で使う Git、gh、Java などは信頼できる絶対ディレクトリから探します。取り込みに gh や Java は不要です。

対象プロジェクトの外に clone し、信頼したコミットと HEAD を照合します。各コマンドが成功した場合だけ次に進みます。

```sh
git clone --single-branch --branch main https://github.com/HirotakaOKA/pstack-codex-port.git
cd pstack-codex-port
git rev-parse HEAD
cd distribution
node pstack.mjs verify
```

以下の表の実行場所はこの README がある `distribution/` です。`PROJECT` は対象ルートの絶対パスに置き換えます。

| 操作 | Linux | PowerShell | CMD |
| --- | --- | --- | --- |
| 配布元の照合 | `./pstack.sh verify` | `.\pstack.ps1 verify` | `pstack.cmd verify` |
| 対象への初回コピー | `./pstack.sh copy-project "PROJECT"` | `.\pstack.ps1 copy-project "PROJECT"` | `pstack.cmd copy-project "PROJECT"` |
| 配置の照合 | `./pstack.sh verify --project "PROJECT"` | `.\pstack.ps1 verify --project "PROJECT"` | `pstack.cmd verify --project "PROJECT"` |
| 呼び出し一覧 | `./pstack.sh list` | `.\pstack.ps1 list` | `pstack.cmd list` |
| 説明を読む | `./pstack.sh show poteto-mode` | `.\pstack.ps1 show poteto-mode` | `pstack.cmd show poteto-mode` |

どの OS でも先頭のラッパーを `node pstack.mjs` に置き換えられます。PowerShell の実行ポリシーを緩める必要はありません。正常時は 0、照合・入力・コピーの異常は 2、ラッパーで Node が見つからない場合は 127 です。`SHA256SUMS` は改変や混入の検知用です。

## 対象へコピーする

1. プロジェクトの状態と、下の登録手順の同名チェックを先に確認します。コピー先は管理下の既存ディレクトリにし、同時編集を止めます。ホームや Codex の設定ディレクトリを対象にせず、リンクやジャンクションを経由しないでください。
2. `node pstack.mjs copy-project "PROJECT"` で **`.agents/plugins/marketplace.json` と `plugins/pstack/` 全体だけ**を対象ルートから同じ位置に置きます。配布元のフォルダー名 `distribution` は付きません。定義の `./plugins/pstack` は対象ルート基準です。配置先が既存、または大文字小文字だけが違う名前があれば停止します。既存の定義を置き換えたり、他のファイルを同期・削除したりしません。設定変更や通信も行いません。
3. `node pstack.mjs verify --project "PROJECT"` でこの2か所だけを照合します。対象の他のプラグインやスキル、設定、未コミットの作業が残っているかも差分で確認します。Git 管理する場合は無視設定、実行属性と改行変換に注意し、別の checkout でも照合します。配布元の `.gitattributes` はプロジェクト全体に適用しないでください。
4. 途中の入出力エラーでは新規ファイルが残り得ます。既存作業を守るため自動で消しません。登録を止め、作業前と比較し、追加したものだけを確認します。

### Git で他の端末へ渡す場合

改行変換が有効な環境では、プロジェクトの管理者と相談し、必要な場合だけ既存の `.gitattributes` に次の2行を追記します。自動では編集しません。必ず最初の `git add` より前に、既存の属性や規約と矛盾しないことを確認します。

```gitattributes
/.agents/plugins/marketplace.json -text
/plugins/pstack/** -text
```

Windows から Linux に渡す場合は、Git の実行属性を保持してください。対象の `git ls-files --stage -- plugins/pstack` と clone 側の `git ls-files --stage -- distribution/plugins/pstack` を比べ、特に `100755` の6ファイルが同じかを確認します。

## Codex CLI に導入する

**コピーだけならここで終了です。** 以下は明示的に有効化する場合の操作で、同じ Codex プロファイルを使う他のプロジェクトにも影響します。実行場所は **対象プロジェクトのルート** です。信頼するプロジェクトだけを登録してください。フック、MCP、予定、外部サービス、専用の子エージェントは追加しません。

1. `codex plugin marketplace list --json` と `codex plugin list --marketplace pstack-local --json` を確認します。同名の配布元が `local` 以外、または `source` が対象ルートと異なる場合は停止します。別の pstack、無効化済みの版、既存キャッシュがある場合も所有者と意図を確認するまで変更しません。
2. 未登録なら `codex plugin marketplace add . --json` を実行します。`marketplaceName` が `pstack-local`、`installedRoot` が対象ルートであることを確認します。
3. `codex plugin add pstack@pstack-local --json` が返した `installedPath` を控えます。**clone の `distribution/` に戻って** `node pstack.mjs verify --cache "実際のinstalledPath"` で照合します。コピーした `plugins/pstack/` をキャッシュとして指定しないでください。照合だけでは有効化を証明できません。
4. **対象ルート**で `codex plugin list --marketplace pstack-local --json` を確認します。`pstack@pstack-local`、版 `0.15.51-codex.1`、`enabled`、`source.path` が対象の `plugins/pstack/` であることを照合します。新しい会話で `$` または `/skills` から `$pstack:poteto-help` を選びます。候補が重なる場合は出所を確認できるまで止めます。[導入の確認](docs/guide/01-setup.md) も参照してください。

## 更新と解除

**更新・無効化・解除の後は新しい会話で確認します。** 既存の会話を再開すると、以前に添付された手順は履歴に残ります。更新前後の手順が並ぶ可能性もあります。進行中の作業は先に止め、必要な状態だけを記録してください。新しい会話では現在の登録元・版・対象 SHA と未完了の操作を確認し、以前の権限や成否を推測で引き継がないでください。

- **従来の登録**　旧配布枝や `distribution/` を直接登録していた場合、既存の配布元を移動・削除しないでください。引き続き同じ配布元を使えます。対象ルートへ切り替える場合だけ、利用中の他のプロジェクトを確認し、同意を得て旧登録を解除してから、上の手順で登録します。同名の登録を2か所に重ねません。
- **更新**　clone 側の `main` で `git status --short`、変更がないことを確認してから `git pull --ff-only origin main` を使います。新しい SHA と配布元を検証します。対象の2か所は前回版と比較し、独自変更があれば停止します。所有者が更新を選んだ場合だけ前回分を別の安全な場所に退避し、初回と同じコピーと照合を行います。登録元と対象の一致を確認して `codex plugin add pstack@pstack-local --json` を実行し、版とキャッシュを再照合します。
- **解除**　対象と配布元を再確認し、実行中の作業を止めてから `codex plugin remove pstack@pstack-local --json` を実行します。一覧で解除を確認後、この専用配布元も不要なら `codex plugin marketplace remove pstack-local --json` を実行し、一覧を再確認します。任意で作った配役ファイル、記録やプロジェクト設定は自動で消しません。変更前の内容と比べ、本人が追加したものだけを個別に戻します。
- **途中で失敗したら**　配布元とプラグインの一覧を再読します。登録だけ済んでいれば、原因が解消したことと登録先を確認してから導入に戻れます。書込み拒否があれば停止し、権限やサンドボックスを緩めないでください。導入の成否が不明なまま削除や再登録を重ねないでください。キャッシュが異なる場合は使用を停止し、既存作業を保全します。

## 操作の違い

- 本家の `/poteto-mode` に対応する CLI の表記は `$pstack:poteto-mode`。名前空間は Codex が付けます。`setup-pstack` だけが自動選択候補です。設定の保存は選択の確認後です。ほかの 59 件は明示的に選び、モードから必要な関連手順を開きます。
- Cursor の常駐モードやルールは自動作成しません。継続する範囲を会話で指定し、「終了」で止めてください。再開時は [作業地点を照合](docs/guide/07-overnight.md) します。並列実行、使用モデル、権限分離、ブラウザー、接続、PR 操作は実際のホストと許可に依存します。
- Desktop のローカル作業では、利用可能なプラグイン画面で同じ配布元・版を確認します。Cloud は別の環境です。端末側で登録しただけでは利用を確認できません。必要な機能が提供されていないときは、資料を手動で読んだ範囲とプラグインとして動いた範囲を分けます。
- [Benny](automations/benny/README.md) はプラグインの候補外で、別途選ぶ下書き用の手順です。投稿や自動処理の登録は行いません。

原著 © 2026 Lauren Tan。[MIT ライセンス](plugins/pstack/LICENSE)。本家や Codex の提供元による公式リリースではありません。
