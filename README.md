# pstack for Codex

本家 pstack 0.15.51 の非公式 Codex 移植版です。

- **利用・インストール:** [配布ブランチ `codex`](https://github.com/HirotakaOKA/pstack-codex-port/tree/codex) を取得し、そちらの導入ガイドに従ってください。リポジトリのルート全体を配布物として登録しないでください。
- **配布内容の参照:** [`distribution/`](distribution/) に検証済み配布コミット [`246b7554`](https://github.com/HirotakaOKA/pstack-codex-port/commit/246b7554218a275e6c0cf0053188dc85872c5692) と同一の内容を収録しています。
- **移植の作業記録:** [`codex-work`](https://github.com/HirotakaOKA/pstack-codex-port/tree/codex-work/work) に分離しています。Linux CLI 0.179.0 の呼び出しは検証済みです。Windows 実機、Desktop、Cloud、実モデルとの操作同等性は未検証です。

## Codex プロジェクトへの導入（CLI）

**通常は、作業プロジェクトに pstack のファイルをコピーしません。** [配布ブランチ `codex`](https://github.com/HirotakaOKA/pstack-codex-port/tree/codex) を作業プロジェクトの外に取得し、フォルダごと固定の場所に置きます。`main` を取得済みなら、その中の `distribution/` を配布元にできます。配布元内の `.agents/plugins/` と `plugins/pstack/` は相対位置を変えないでください。

1. **配布元のルート**（`.agents/plugins/marketplace.json` がある場所）で `node pstack.mjs verify` を実行します。[同名の登録がないことを確認後](distribution/README.md#codex-cli-に導入する)、`codex plugin marketplace add . --json`、次に `codex plugin add pstack@pstack-local --json` を実行します。
2. **作業プロジェクトのルート**で、同じ Codex プロファイルの新しい会話を開き、`$pstack:poteto-mode` を選びます。作業プロジェクトの `.agents/skills/` にスキルを個別コピーする必要はありません。
3. **任意:** 専用の子エージェントを使うときだけ、配布元の [`plugins/pstack/roles/`](distribution/plugins/pstack/roles/) から必要な `.toml` を作業プロジェクト直下の `.codex/agents/` へ同名でコピーします。既存ファイルは上書きしません。配役を保存する場合のみ `$pstack:setup-pstack` で、プロジェクト直下の `.codex/pstack-models.json` を指定できます。

**更新時は取得したブランチに合わせます。** `main` を取得した場合は `git pull --ff-only origin main` の後、`distribution/` 内で照合・再導入します。配布用の `codex` を取得した場合は `git pull --ff-only origin codex` の後、そのフォルダのルートで同じ作業を行います。

`upstream/`、調査文書、作業ブランチは導入不要です。詳しい手順は [配布ガイド](distribution/README.md) を参照してください。

## 任意のプロジェクトスキル `manage-agent-memory`

後から使う開発知見を、根拠や対象の版と一緒に探し、依頼したときだけ記録できます。pstack がなくても使えます。作業の再開は従来の `recall` や `poteto-mode`、判断ログは `show-me-your-work`、スキルの改善案は `reflect` が引き続き担当します。

1. `main` の [companion/manage-agent-memory](companion/manage-agent-memory/) を使います。`codex` 枝と `distribution/` には含まれません。対象プロジェクトのスキル一覧や配置先に同名のものがあれば、上書きや二重配置を避けてください。
2. Linux・Windows とも、選んだプロジェクトのルートに `.agents/skills/manage-agent-memory/` を新規作成し、上記フォルダー内の5ファイルを、サブフォルダーを保ったままコピーします。リンクやジャンクションは使いません。プラグインの再登録や設定変更は不要です。
3. 対象プロジェクトで Codex を開き、スキル一覧で配置したパスのものを選び、`$manage-agent-memory` と明示します。見えない場合は新しいセッションで確認してください。名前を説明するだけなら `manage-agent-memory` と書きます。CLI では引用内の `$` 付きの名前にも本文が添付されます。

- 参照例　`$manage-agent-memory 商品コードの取り込みに関する知見と根拠を教えて。変更はしないで。`
- 更新例　`$manage-agent-memory 今回確認した先頭ゼロの扱いを、対象版と根拠を添えてこのプロジェクトの知見に記録して。`

既存の保存規約が優先です。新規の既定は `knowledge/<category>/<slug>.md` で、[書式](companion/manage-agent-memory/references/record.md)と[架空の例](companion/manage-agent-memory/references/example.md)を参照できます。Codex が記録手順を実施します。安全に YAML や競合を確認できない場合は保存を保留します。常駐処理や専用の検査プログラムはありません。解除時は今回配置したスキルだけを検出範囲外へ移し、記録は残します。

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
