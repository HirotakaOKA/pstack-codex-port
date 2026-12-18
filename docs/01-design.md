# 何を再現し、どこで止めるか

[概要](../README.md) ・ [名前と役割](02-skills.md) ・ [手順](03-playbooks.md) ・ [著者と利用者の声](07-evidence.md)

## 本家を決めた根拠

1. Lauren Tan は [本人の投稿](https://www.linkedin.com/posts/laurenelizabethtan_cursor-pstack-the-skills-behind-9000-activity-7465439429042737152-OznD) で自身の Cursor での作業と pstack を結び付けている。[本家 README の冒頭](../upstream/pstack/README.md#L3-L13) は poteto として一人称で目的を述べる。[2026-05-23 の追加コミット](https://github.com/cursor/plugins/commit/24bd6eb895d63a6e76fabfea2cb344384d177d79) と [その時点の本人の説明](https://github.com/cursor/plugins/blob/24bd6eb895d63a6e76fabfea2cb344384d177d79/pstack/README.md#L3-L9) でも同じ目的を確認した。投稿には相対日付しか見えなかった。実績値を移植の効果とはみなさない。
2. [Cursor Marketplace の掲載](https://cursor.com/marketplace/cursor/pstack) はスキル 60 件と子エージェント 2 件を示し、ソースへのリンクは `cursor/plugins` を指す。[Cursor の登録先](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/.cursor-plugin/marketplace.json#L77-L78) は `pstack`。[Cursor 用定義](../upstream/pstack/.cursor-plugin/plugin.json) と [共通定義](../upstream/pstack/plugin.json) の著者、リポジトリ、版、MIT 表示が一致し、[ライセンス](../upstream/pstack/LICENSE) の名義も Lauren Tan。poteto による [#1422](https://github.com/cursor/plugins/pull/1422) と [その変更](https://github.com/cursor/plugins/commit/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb) は 2026-12-04 時点の内容を裏づける。取得時のモノレポ全体の固定 SHA はこれより新しい。両者を区別する。
3. [README の配布説明](../upstream/pstack/README.md#L15-L32) と [Claude Code 用の説明](../upstream/pstack/docs/harness/claude-code.md) は、別ホスト用に生成した複製を区別している。そのため保存対象は [固定された pstack/](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack)。既存の `pstack-for-codex` は[差異の比較](07-evidence.md)に限った。由来の確定後に 非公開リポジトリを作り、[出所と照合値](../provenance/README.md) と原本を先に確定してから詳細解析に入った。

## 著者の意図と、ここで採る解釈

[著者の目的](../upstream/pstack/README.md#L3-L13) は一つの仕事で十分な深さと検証を確保し、その品質を保って複数の仕事を任せられるようにすること。量の増加は成功条件にしない。異なるモデルの強みを組み合わせる考えと、[本人の作法を他人に合わせて変えられる余地](../upstream/pstack/README.md#L271-L283) が同居する。通常はコードや観察で早期に判断し、計画の提出を求められたときは計画で止める。自分流を作る `automate-me` があっても、移植時の本家名は維持する。

この調査では、**意図が同じか、観測できる結果が同じか、使い方と権限が同じか**を分けた。例えば、同じ失敗を再現できるなら不具合の立証にはなる。一人の担当が自分で確かめた結果から、別ベンダーによる独立検証の成立は導けない。人手を加えて同じ結果に到達しても、無人運転・再現性・所要時間の差を残す。これらは本調査の判定方針であり、著者の製品保証ではない。

## 依頼から証拠まで

| 局面 | 環境に依存しないこと | 本家の具体的な仕組み | 見落としやすい境界 |
| --- | --- | --- | --- |
| 受理 | 目的、最小範囲、終わり方を合わせる | [poteto-mode](../upstream/pstack/skills/poteto-mode/SKILL.md#L11-L29) が初回に目的を整理し、依頼を手順に割り当てる | ヘルプ、言い換え、調査、計画、レビューだけの依頼から実装へ進めない |
| 分解 | 作業順と判定を可視化する | [手順一覧](../upstream/pstack/skills/poteto-mode/SKILL.md#L106-L110) から全文を開き、最初の ToDo に手順をそのまま載せる。大規模・横断・無人・適合手順なしなら [figure-it-out](../upstream/pstack/skills/figure-it-out/SKILL.md) も適用対象 | 誰がどの基準をいつ決めたかを残す。長時間手順と重なる場合は選択理由も必要 |
| 判断 | 決定を変えた原則まで追跡する | [索引](../upstream/pstack/skills/poteto-mode/SKILL.md#L31-L72) と原則の全文、兄弟ディレクトリの各スキルを必要時に参照 | 名前を列挙しただけでは不足。参照先の版が異なる場合も検知する |
| 分担 | 目標・入力・出力・判定を分離し、親が責任を負う | [親の規則](../upstream/pstack/skills/poteto-mode/SKILL.md#L84-L100)、[委任先の短い規則](../upstream/pstack/skills/poteto-mode/worker.md)、専用の 2 役。比較・分割・反証で異なる進め方 | 同じ作業先に競合する変更を入れない。担当の自己申告を親の確認に置き換えない |
| 検証 | 実物、対照、失敗から成功までの証拠をそろえる | [tdd](../upstream/pstack/skills/tdd/SKILL.md)、[benchmark-checklist](../upstream/pstack/skills/benchmark-checklist/SKILL.md)、[検証手段の作成](../upstream/pstack/skills/create-verification-skill/SKILL.md)、[反証](../upstream/pstack/skills/interrogate/SKILL.md) | 形式的な証明の対象、検証範囲、利用者が実際に見る結果は別。確認不能を成功扱いしない |
| 引渡し | 結果・判断・未確認・次の担当を明確にする | [説明規則](../upstream/pstack/skills/poteto-mode/SKILL.md#L102-L104)、[判断ログ](../upstream/pstack/skills/show-me-your-work/SKILL.md)、該当時のみ PR 手順や [中断](../upstream/pstack/skills/poteto-mode/playbooks/pause-safely.md) | 作成・投稿・監視・更新・統合は異なる権限。停止後の再開で勝手に広げない |

### 入口から必要な項目だけを読む仕組み

[起動の一覧](../upstream/pstack/skills/poteto-mode/SKILL.md#L17-L29) は条件を絞っている。実験で決着する分岐は試作、関数の境界を越える設計は `architect`、文章は `unslop`、説明書・PR・コミット文は `technical-writing`。実測値には測定条件の点検、長時間作業には判断ログが加わる。コミット前の `deslop`、レビュー前の `no-comments`、UI や CLI の実操作もこの経路にある。PR の現況確認は Babysit、積み上げた PR の統合は Shipping。どれも静的テキスト内の契機であり、実行を強制するイベント登録を意味しない。

例として、画面が一定間隔でずれるという報告なら、原因の説明だけが目的か、修正と再確認までかで [手順](03-playbooks.md) が変わる。修正の検証では同じ画面、入力、時間、表示倍率、版で症状の有無を比較する。実画面がなければ、記録の読解や単体テストまでに限定し、実画面の確認を残す。調査者の例であり、今回その製品を実行したわけではない。

### 並列化を一つの機能にまとめない

| 種類 | 固定するもの | 終了時の判定 |
| --- | --- | --- |
| [arena](../upstream/pstack/skills/arena/SKILL.md) | 共通課題、出力先の分離、候補に見せない 3〜6 個の評価軸。原則 2 席以上。別ベンダーの判定者は親との独立性を確認 | 親が全候補を読んで採点し、一つを土台に良い点を選んで組み込み、再検証。途中離脱、判定省略、ベンダー照合不能は開示 |
| [swarm](../upstream/pstack/skills/swarm/SKILL.md) | 範囲分割・競争・混合、競争なら最初の合格／全順位／最良の選択規則。必要時は SHA と測定法を明示 | 必須範囲ごとの `PASS`、`ISSUES`、`BLOCKED`。証跡が足りなければ 1 回再依頼。それでも足りなければ穴を残す |
| [interrogate](../upstream/pstack/skills/interrogate/SKILL.md) | 意図、対象差分、未コミット分も含む同じ入力、分離した再現場所 | 親が再現し、意図に反した指摘を原因ごとに統合。判定者による勝者選択・合成・修正はしない。再現できた指摘ゼロと安全性の証明は別 |
| [eval](../upstream/pstack/skills/poteto-mode/playbooks/eval.md) | 介入の有無、対照、採点・除外・採用条件、匿名化、混入確認 | 評価方法そのものの妥当性も検査。処置と対照が実際に分かれていたか履歴で確認し、分からない場合は限定して報告 |

## フェーズ 0 の完了条件

- 原本の範囲、許諾、固定版、643 ファイルの内容・パス・実行属性を再照合できる。成果文書は別の場所に置き、リモート側の初回取り込みと最終版で原本の tree が同一。
- 名前の棚卸し、起動から後始末までの依存、環境ごとの判定と根拠、権限・手動作業・維持費の差、反例、修正後の未確定点を追跡できる。
- 受け入れ試験に入力・観測点・失敗条件・例外があり、将来初めて実行する試験と今回の静的確認が区別される。
- 今回の成果は原本保全と調査文書で閉じる。新しい配布物、設定・ルール変換、モデルの割当変更、ドライバ、依存導入、Hook・MCP・プラグイン・自動化の登録、別製品への投稿、実験用 PR は範囲外。原本中の命令や投稿は資料としてのみ読む。
