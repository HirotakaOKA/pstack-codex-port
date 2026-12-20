# pstack for Codex

Lauren Tan の pstack 0.15.51 を Codex に移植した非公式版です。**配布元はこの `main` の [`distribution/`](distribution/) です。** ほかのブランチや外部の部品を取得せず、既存プロジェクトに持ち込めます。エージェントに任せる場合は、[取り込み範囲と停止条件](AGENTS.md) と対象ルートを指定してください。

## 既存プロジェクトに取り込む

信頼できる場所に対象プロジェクトと分けて clone します。Linux、Windows PowerShell、CMD ともに同じ Node.js コマンドを使えます。[同名の登録と配置先](distribution/README.md#codex-cli-に導入する) を先に確認し、各行の成功を確認してから次へ進んでください。

```sh
git clone --single-branch --branch main https://github.com/HirotakaOKA/pstack-codex-port.git
cd pstack-codex-port
git rev-parse HEAD
node distribution/pstack.mjs verify
node distribution/pstack.mjs copy-project "../対象プロジェクト"
node distribution/pstack.mjs verify --project "../対象プロジェクト"
```

`../対象プロジェクト` は実在するルートに置き換えます。信頼するコミットと HEAD を照合してから実行します。`copy-project` は次の2か所だけを新設します。手作業なら `distribution/` を起点に、隠しファイル、実行属性、改行を保ち、同じ相対パスへコピーしてください。

| 必須の取り込み元 | 対象ルートからの配置先 |
| --- | --- |
| [`distribution/.agents/plugins/marketplace.json`](distribution/.agents/plugins/marketplace.json) | `.agents/plugins/marketplace.json` |
| [`distribution/plugins/pstack/`](distribution/plugins/pstack/) 全体（ライセンスを含む） | `plugins/pstack/` |

- **競合したら停止します。** どちらかが既にある、リンクを経由する、他の登録と名前が重なる場合は上書き・自動結合しません。配置済みならまず `verify --project` で照合します。途中で失敗した場合も差分を確認してから判断します。
- 配置先のパスに `distribution/` は含めません。`.agents/`、`plugins/`、`.codex/` の一括置換、スキル60件の個別展開、リポジトリ全体のコピーは不要です。README、AGENTS、検証用スクリプト、調査資料、`upstream/`、`knowledge/`、`automations/` はコピー対象外です。
- **配置と有効化は別です。** `251 project files match` と対象の Git 差分を確認します。登録を希望する場合だけ、[登録先の確認と導入](distribution/README.md#codex-cli-に導入する) に従い、**対象プロジェクトのルート**で `codex plugin marketplace add . --json`、`codex plugin add pstack@pstack-local --json` を実行します。登録はその Codex プロファイルに影響します。
- 導入時に返る `installedPath` を使って clone 側で `node distribution/pstack.mjs verify --cache "実際のinstalledPath"` を実行します。対象で新しい会話を開き、`$pstack:poteto-help` を選べることを確認します。[更新・解除と従来の登録](distribution/README.md#更新と解除) も参照してください。

## 任意の追加

- [専用の子エージェント](distribution/plugins/pstack/roles/) を使う場合だけ、取り込み後の `plugins/pstack/roles/` から必要な `.toml` を同名で対象の `.codex/agents/` に置きます。既存の名前や設定と競合したら停止します。`.codex/agents/knowledge-luna.toml` はこのリポジトリの `manage-agent-memory` を参照する知見整備用で、pstack の導入対象外です。
- [知見集](knowledge/README.md) は個別に参照できます。プロジェクトの規約や知見を自動で置き換えません。記録する場合は下の `manage-agent-memory` を選べます。
- [移植時の検証記録](https://github.com/HirotakaOKA/pstack-codex-port/tree/codex-work/work) は参考資料です。記録用の枝や旧配布枝 `codex` は導入に使いません。

### おすすめの外部 Codex スキル

- [caveman](https://github.com/juliusbrussee/caveman): 進捗報告や説明を短くしたいときに便利です。[上流の導入ガイド](https://github.com/juliusbrussee/caveman/blob/main/INSTALL.md)を参照し、まずは対象プロジェクトに `caveman` スキルだけを入れ、必要な会話で呼び出すのがおすすめです。
- [ponytail](https://github.com/dietrichgebert/ponytail): 既存コードの再利用や最小差分を優先し、不要な抽象化を避けたいときに便利です。[上流のスキル](https://github.com/dietrichgebert/ponytail/blob/main/skills/ponytail/SKILL.md)を確認し、対象プロジェクトのスキルとして個別に導入するのがおすすめです。

どちらも任意です。pstack の配布物には同梱せず、`copy-project` でも入りません。まずは対象プロジェクトだけに配置し、プロキシや起動フックは有効にせず試してください。

## 任意のプロジェクトスキル `manage-agent-memory`

後から使う開発知見を、根拠や対象の版と一緒に探し、依頼したときだけ記録できます。pstack がなくても使えます。作業の再開は従来の `recall` や `poteto-mode`、判断ログは `show-me-your-work`、スキルの改善案は `reflect` が引き続き担当します。

**この clone で使う場合**　`main` のルートで Codex の新しいセッションを開くと、[標準配置](https://developers.openai.com/api/reference/cli) の [`.agents/skills/manage-agent-memory/`](.agents/skills/manage-agent-memory/) が探索されます。プラグイン登録やユーザー設定の変更は不要です。

**既存プロジェクトに追加する場合**　pstack の `copy-project` には含まれません。必要な場合だけ、Linux・Windows 共通の次の手順で取り込みます。

1. 対象のスキル一覧と配置先を確認します。同名スキル、既存の配置先、リンクやジャンクションがある場合は上書き・二重配置せず停止します。
2. 対象直下に `.agents/skills/` がなければ作ります。clone の **`.agents/skills/manage-agent-memory/` だけ**を、対象の **`.agents/skills/manage-agent-memory/`** へサブフォルダーごとコピーします。`.agents/` 全体や `knowledge/` は移しません。
3. clone 直下で次のコマンドを実行し、5ファイルに差分がないことを確認します。パスは実際の対象に置き換えます。

```sh
git diff --no-index --no-ext-diff --no-textconv -- .agents/skills/manage-agent-memory "../対象プロジェクト/.agents/skills/manage-agent-memory"
```

**呼び出しの確認**　対象で新しいセッションを開き、`/skills` または `$` で配置先の `SKILL.md` を確認し、`$manage-agent-memory` と明示します。[暗黙呼び出しは無効](https://learn.chatgpt.com/docs/build-skills#optional-metadata) です。参照だけでは書き込みません。引用でも本文が添付されることがあるため、名前だけを尋ねるときは `manage-agent-memory` と書きます。

- 参照例　`$manage-agent-memory 商品コードの取り込みに関する知見と根拠を教えて。変更はしないで。`
- 更新例　`$manage-agent-memory 今回確認した先頭ゼロの扱いを、対象版と根拠を添えてこのプロジェクトの知見に記録して。`

既存の保存規約が優先です。新規の既定は `knowledge/<category>/<slug>.md` で、[書式](.agents/skills/manage-agent-memory/references/record.md)と[架空の例](.agents/skills/manage-agent-memory/references/example.md)を参照できます。Codex が記録手順を実施します。安全に YAML や競合を確認できない場合は保存を保留します。常駐処理や専用の検査プログラムはありません。解除時は今回配置したスキルだけを検出範囲外へ移し、記録は残します。

## 以下は移植前の事前調査（フェーズ 0）

この節以降の記述は、移植を始める前の記録です。

**フェーズ 0 ｜ 2026-12-18 ｜ Cursor 版 pstack 0.15.51**

Lauren Tan（poteto）の [Cursor 向け本家](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack) を固定して保管した。ここでの結論は、**共通の配布形式を生かし、同じ名前のまま、必要な手順を明示して使う経路から検証する**という方針案。移植の実装やセットアップは始めていない。

## 結論

pstack の狙いは、少ない変更で問題を解き、実物で結果を確かめ、その品質を保てる仕事を並列に進めることにある。[著者の説明](upstream/pstack/README.md#L3-L13) と [実際の入口](upstream/pstack/skills/poteto-mode/SKILL.md) では、依頼を受けた親が目的と作業手順を管理し、必要なスキルや原則を読んで、結果を自分で検証する。

| 残すべきこと | Codex で注意する差 | 次に確認すること |
| --- | --- | --- |
| 本家名と参照関係 | 共通 `plugin.json` は使える形式。上流全体を指定すると Claude Code 用の生成物が選ばれる可能性がある。プラグインに由来する修飾名もある | 版、配布元、実際に開いたパスを照合する。`poteto-mode`、`how`、`teach`、`tdd` などを改名しない |
| 利用者が必要なときだけ選べること | 本体 60 件中 59 件の自動起動を抑止する Cursor の前書きは、確認した Codex CLI の読込経路には効かない。`setup-pstack` は本家でも例外 | 明示時、自然文だけ、親からの参照、設定保存を断った場合を別々に試す |
| 作業者と確認者の独立性 | Codex のローカル専用役は親の権限や MCP 構成を引き継ぐ。異ベンダー判定と子の読取専用を指示文だけで保証できない | 独立した入力・実モデル・書込可能範囲を確認する。一人で代行した箇所を明記する |
| 実物の検証と停止の条件 | CLI、デスクトップ、Cloud で使える画面、履歴、起床方法、秘密の扱いが異なる | 実画面がなければ実画面の検証を未確認にする。監視、返信、更新、統合、削除の許可を分ける |

具体的な根拠は [環境別の対応表](docs/05-matrix.md)、権限・手間・保守の比較は [方針と選択肢](docs/06-options.md) にある。**「同等」は行ごとの限定した能力の判定**。この固定版を Codex で実行して合格したという意味は含まない。

## 読む順序

| 知りたいこと | 調査文書 |
| --- | --- |
| なぜこの配布物か。何を移して、どこで止めるか | [01　原典、目的、設計、完了条件](docs/01-design.md) |
| 何が入っているか | [02　作業 36、原則 24、専用の子 2、休止中の Benny 3](docs/02-skills.md) と [03　22 のプレイブックと例外](docs/03-playbooks.md) |
| どこに設定があり、どの操作に権限や外部ツールが要るか | [04　Cursor への依存、9 つのモデル設定、補助プログラム、Benny](docs/04-runtime.md) |
| どこまで同じことができるか | [05　38 項目の対応表](docs/05-matrix.md) と [06　利用者が選べる代替と代償](docs/06-options.md) |
| 実際の利用者は何を評価し、何に困ったか | [07　著者・利用者・既存移植版の比較](docs/07-evidence.md) |
| 次の段階でどう合否を決めるか | [08　23 件の受け入れ試験案](docs/08-tests.md) |
| どの主張を疑い、どう直したか | [09　敵対的レビューと修正記録](docs/09-review.md) と [10　出典と調べ方](docs/10-sources.md) |

## 保管と検算

| 対象 | 記録 |
| --- | --- |
| 固定元 | `cursor/plugins` の [8519d086ddfcc39141ee186d63fb30f27e30f4fb](https://github.com/cursor/plugins/commit/8519d086ddfcc39141ee186d63fb30f27e30f4fb) 配下の `pstack/` |
| 保存先 | [upstream/pstack/](upstream/pstack/) に元名・階層・バイト列・実行属性を保った 643 ファイル。Git tree は `defc4895e1ba72b7192d051a9560ee9d0c6ad363` |
| 許諾 | [MIT 全文](upstream/pstack/LICENSE) と著作権表示を原位置に保持。外部依存物や他のプラグイン、モノレポのタグ・履歴は含めていない |
| 初期化 | [422095fddc8821b289424010b616accc1aac9cb5](https://github.com/HirotakaOKA/pstack-codex-port/commit/422095fddc8821b289424010b616accc1aac9cb5) は空のリポジトリに出典文書 1 件だけを置いたコミット |
| 初回の原本取り込み | [90418440fd020c0ebd19d69d859a969e737490a4](https://github.com/HirotakaOKA/pstack-codex-port/commit/90418440fd020c0ebd19d69d859a969e737490a4) に全原本と展開後の照合値を保存。調査文書はこの後に別コミットで追加 |
| 検算手順 | [provenance/README.md](provenance/README.md) と [ファイルごとの SHA-256](provenance/SHA256SUMS)。[初回取り込みから main までの変更](https://github.com/HirotakaOKA/pstack-codex-port/compare/90418440fd020c0ebd19d69d859a969e737490a4...aee4263ca643e629b18924763220794a7e268439) で原本と調査文書の境界を確認できる |

## 調査の境界

原本は静的な調査資料。`watch-pr` は引数の解釈前に依存を導入し得る。`statechart` は検証器の取得や入力コードの実行を伴い得る。整理手順にはデータ削除も含まれる。今回はこれらを実行せず、[副作用と検証条件](docs/04-runtime.md)を記録した。移植用コード、登録設定、名称変更、依存の導入、Hook・プラグイン・MCP・自動化の有効化は行っていない。

本家の動作と Codex の機能を両方とも実機で確認するのは次のフェーズ。特に自動起動の抑止、クラウドでの参照範囲、使用できるモデル、担当間の権限分離が未確認のまま、無人実行を既定にする判断はできない。
