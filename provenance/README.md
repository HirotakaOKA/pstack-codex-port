# Cursor 版 pstack の取り込み記録

2026-12-18（UTC）に [cursor/plugins の固定版](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack) から、公式プラグインの配布単位である `pstack/` を取得した。保存先は `upstream/pstack/`。同じ名前と相対パスを保ち、改行・実行属性を含めて原本のまま保存する。

| 確認項目 | 記録 |
| --- | --- |
| 取得元 | `https://github.com/cursor/plugins` の `main` を取得時に固定 |
| コミット | [`8519d086ddfcc39141ee186d63fb30f27e30f4fb`](https://github.com/cursor/plugins/commit/8519d086ddfcc39141ee186d63fb30f27e30f4fb) |
| バージョン | `0.15.51`。両マニフェストの name は `pstack`、author は Lauren Tan、license は MIT |
| pstack の Git tree（SHA-1） | `defc4895e1ba72b7192d051a9560ee9d0c6ad363` |
| 原本の内訳 | 643 ファイル、6,598,249 バイト。通常 638 件、実行属性付き 5 件。シンボリックリンク、サブモジュール、Git LFS ポインターなし |
| [SHA256SUMS](SHA256SUMS) 自体の SHA-256 | `93218c518349aa5f322f317e00d1d2e9aba1579e2996e1c4fbb5f158d3f0b2d0` |
| 取得時の [tar.gz](https://codeload.github.com/cursor/plugins/tar.gz/8519d086ddfcc39141ee186d63fb30f27e30f4fb) の SHA-256 | `680e046c0f11c34a18b940817a98a150b1f2762498f174727a37cdc896c0edbf`。GitHub 側の再圧縮で変わり得るため、同一性判定には展開後の値を使う |

## 出所と範囲

[著者の README](../upstream/pstack/README.md) 冒頭で poteto 本人が Cursor で使う技能群として説明している。[Cursor 用定義](../upstream/pstack/.cursor-plugin/plugin.json) と [共通定義](../upstream/pstack/plugin.json) に同一の著者・版・配布先が記載され、[リポジトリの配布一覧](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/README.md) も Lauren Tan の `pstack/` を指す。既存の Codex 移植版、他のプラグイン、モノレポ共用物、タグと親履歴は取り込んでいない。

[LICENSE](../upstream/pstack/LICENSE) は MIT、Copyright (c) 2026 Lauren Tan。複製・再配布時に著作権表示と許諾表示を含める条件があるため、免責条項を含む全文を元の場所に保持した。固定版のリポジトリ直下および `pstack/` 内に別の NOTICE は見当たらず、配布元ツリー内の除外・改名・代替はゼロ。外部リンク先の素材・依存物は別途取得していない。新規文書のライセンスをここで定めるものではない。

## 照合方法

[GitHub Git Trees API](https://api.github.com/repos/cursor/plugins/git/trees/8519d086ddfcc39141ee186d63fb30f27e30f4fb?recursive=1) の応答に省略がないことを確認した。アーカイブのうち対象プレフィックス配下の正規ファイルだけを取り出し、パス集合、ファイル長、実行属性、Git blob ID を突合し、配下の Git tree も全件再計算した。展開後に全ファイルの SHA-256 を再検証した。コードやフックの実行は不要。

リポジトリのルートから以下を読み取り専用で確認できる。1 行目は余分な追跡ファイルや実行属性の差を含めて比較し、2 行目は作業コピー上の内容を検証する。2 行目には GNU coreutils が必要。改行変換を行う作業コピーでは Git 内の値と一致しないことがある。

```sh
git rev-parse HEAD:upstream/pstack
(cd upstream && sha256sum --check --strict --quiet ../provenance/SHA256SUMS)
```
