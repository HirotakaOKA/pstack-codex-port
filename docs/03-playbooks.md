# 22 のプレイブックと停止条件

[一覧に戻る](../README.md) ・ [スキルの対応表](02-skills.md) ・ [受け入れテスト案](08-tests.md)

プレイブックは [poteto-mode の末尾](../upstream/pstack/skills/poteto-mode/SKILL.md#L106-L110) から読む作業手順。独立したスキルとして数えない。リンクの表記はファイル名に合わせた。表の「本家」は静的に読んだ手順、「移植時」は同じ結果と見なすための提案。ここで言及する実行・PR・削除は今回行っていない。

## 問いを調べる、設計を決める

| 手順 | 本家が求める観察・出力 | 移植時に守る境界 |
| --- | --- | --- |
| [investigation](../upstream/pstack/skills/poteto-mode/playbooks/investigation.md) | コードの流れを追い、動機は `why`。出典付きの説明か選択肢と判断を返す | 調査だけなら変更・PR・監視なし。実装が必要なら合意した別の作業に切り替える |
| [runtime-forensics](../upstream/pstack/skills/poteto-mode/playbooks/runtime-forensics.md) | 稼働中の CPU・ヒープ・表示などを採取し、原因候補を計測してソース位置へ戻す | 修正なし。実行中の計測注入や一時差し替えは対象プロセスを変え得る。読取権限だけなら採取済み資料に限定し未証明とする |
| [trace-forensics](../upstream/pstack/skills/poteto-mode/playbooks/trace-forensics.md) | 既存の記録を形式別に解析し、フレーム・保持経路・待機原因を特定 | 再実行で記録を置換しない。対応する記録の比較ができなければ仮説。シンボルの欠落も開示 |
| [prototype](../upstream/pstack/skills/poteto-mode/playbooks/prototype.md) | 判断したいことを一つ決め、隔離した使い捨て試作で案を切り替えて観察 | 速度優先の例外。画面や時刻の証拠と選択理由を残す。採用案の製品化は別の Feature |
| [multi-phase-plan](../upstream/pstack/skills/poteto-mode/playbooks/multi-phase-plan.md) | 計画が成果。依存関係・担当範囲・順序・単体／実機／性能の合否を PR 単位で記載 | 明らかな小変更なら理由を述べて終了。計画提出後は実行許可を待つ。操作を変える PR は利用者のレビュー待ち |
| [eval](../upstream/pstack/skills/poteto-mode/playbooks/eval.md) | 候補、対照、課題、採点、除外条件、昇格基準を事前固定。出力を匿名化し決定的検査を優先、必要時は親と別ベンダーの判定者 | 順序反転・長さの偏り・負例・反復を必要に応じて使い、履歴から処置と混入を検証。履歴がなければ遵守を確認できない。自己申告を代用しない |

## 直す、作る、改善を測る

| 手順 | 本家が求める観察・出力 | 移植時に守る境界 |
| --- | --- | --- |
| [bug-fix](../upstream/pstack/skills/poteto-mode/playbooks/bug-fix.md) | 実際の対象で再現し、仮説を絞る。実装を委任、同じ条件で再検証。失敗から成功への記録を添える | 安価なローカルテストなら `tdd`。高価・不明確な場合の例外があっても、別の画面や別条件での成功では閉じない |
| [feature](../upstream/pstack/skills/poteto-mode/playbooks/feature.md) | `architect`、先行条件・独立作業・共有状態・最小分割の 4 項目。担当に型と範囲を渡し、設計が分かれるなら `arena` | 手順 4 は委任が原則必須。子を作れない子自身が担当する例外にもレビュー分離が必要。親が黙って単独で済ませない |
| [refactoring](../upstream/pstack/skills/poteto-mode/playbooks/refactoring.md) | 変更前の振る舞いをテスト・スナップショット等で固定し、小刻みに変形。前後同等性と読解負荷の改善を示す | 挙動変更は分離し、型検査だけで代用しない。使用側の移行と旧 API の撤去は一組 |
| [perf-issue](../upstream/pstack/skills/poteto-mode/playbooks/perf-issue.md) | 実測を基準に、不要な仕事の除去から並列化や高速化まで順に検討。前後の記録と差を返す | `benchmark-checklist` で律速と条件を確認。目標で止める一回の改善と継続探索を区別 |
| [hillclimb](../upstream/pstack/skills/poteto-mode/playbooks/hillclimb.md) | 実負荷で識別力を確かめた測定系と単一指標を固定。一度に一仮説、ノイズ以上の改善と回帰なしを確認し、採否を一行ずつ記録 | 採用ごとに小さく確定。目標到達または残案が費用に見合わず終了。一般ログとは別の `decision.tsv` に注意 |
| [visual-parity](../upstream/pstack/skills/poteto-mode/playbooks/visual-parity.md) | 変更前に状態別の基準画像を確保し、実際の対象で画素差ゼロを確認 | 基準・検査器を都合よく更新しない。フォント、倍率、描画器、OS の差は記録し、目視だけなら部分検証 |
| [authoring-a-skill](../upstream/pstack/skills/poteto-mode/playbooks/authoring-a-skill.md) | Cursor 組込みの `create-skill` を使い、名前・説明・参照・構造上の振る舞いを確認 | 作成支援ツールと生成されるスキルを区別。手作業なら利用者が構造を確認する手間が増える。今回は生成なし |

## 長時間作業と再開

| 手順 | 本家が求める観察・出力 | 移植時に守る境界 |
| --- | --- | --- |
| [autonomous-run](../upstream/pstack/skills/poteto-mode/playbooks/autonomous-run.md) | 完了を真偽判定できる条件にし、イベント監視と予備の定時確認、または定時確認で反復。毎回の採否を残す | 自動再開不能なら次の確認時刻・条件・担当を明示。停滞を成功にせず、真の行き止まりは報告。範囲外の書き込み権限は増やさない |
| [pause-safely](../upstream/pstack/skills/poteto-mode/playbooks/pause-safely.md) | 明示的な停止時に原子的な区切りを作り、入れ子の担当を止め、作業中の変更と再開メモを保存 | コミットできる場合に限り自分の作業を保全。新たな公開・push の根拠にはならない。`/tmp` だけでは別の端末に渡らない |
| [session-pickup](../upstream/pstack/skills/poteto-mode/playbooks/session-pickup.md) | 対象の履歴・クラウド URL・ブランチから経過と未了分を復元。再実行の重複を避け、主張を現物で確認 | `pause-safely` の再開メモを必ず探す明示手順はない。再開点、メモの所在、許可範囲を引継ぎ時に明示 |
| [worktree-cleanup](../upstream/pstack/skills/poteto-mode/playbooks/worktree-cleanup.md) | 容量、統合状況、利用中・固定中の会話、変更を監査し、作業ツリーやシミュレーター等の整理前後を比較 | **高リスクの例外**。原本は未追跡を捨てられる場合として扱う。無視ファイル、未送信作業や別利用者の状態まで確認できなければ一覧提示で止める。削除の同等性を主張しない |

## PR を扱う

| 手順 | 本家が求める観察・出力 | 移植時に守る境界 |
| --- | --- | --- |
| [opening-a-pr](../upstream/pstack/skills/poteto-mode/playbooks/opening-a-pr.md) | 作業を分離し `deslop`、小さなコミット、意味のある題名と短い本文。通常はレビュー可能な PR を開く | 「全手順の末尾」という総論に対し、調査・計画・停止などの個別規定が優先。PR 作成が監視や統合の許可になることはない |
| [babysit](../upstream/pstack/skills/poteto-mode/playbooks/babysit.md) | `check` は一回、`threads-only` は議論のみ、`drive` は統合準備まで。衝突→議論→CI の順に確認 | 衝突は担当に返す。単独ではリベース、対象変更、強制更新、統合を行わない。[Bugbot の判断基準](../upstream/pstack/skills/poteto-mode/references/bugbot-triage.md) で実証・反証・要判断を区別 |
| [shipping](../upstream/pstack/skills/poteto-mode/playbooks/shipping.md) | 実装者以外が PR ごとに親と先端を実地比較。下から連続して合格した区間だけを一つずつ統合し、統合先と完了状態を再読 | 実行前の権限確認が前提。キュー投入は統合未完了。再積み上げ後はパッチと検査対象を再確認。結果を転用できない検査や変化した箇所は再検証 |
| [autopilot-full](../upstream/pstack/skills/poteto-mode/playbooks/autopilot-full.md) | 許可した対象だけ、原則独立した PR ごとにクラウド担当。コード確定時に独立の `swarm`、各先端で CI、権限があれば担当が統合。親は証跡・停滞・基準緩和を監査 | 大変更は再び全検証、小変更は一人で再検証、文言のみ等の例外あり。担当の自ブランチ更新権限は Babysit 単独と異なる。保護ルールを迂回しない。停止指示は全担当へ |
| [autopilot-stack](../upstream/pstack/skills/poteto-mode/playbooks/autopilot-stack.md) | Full の検証を継承し、依存がある PR だけを積む。親の変更を上へ反映し、現在の先端が検証済みで CI 成功なら引き渡す | **統合禁止**。引渡し後の追加 push も再許可が必要。再開や定時確認のたびに例外が残ることを確認する |

## 手順の選択に迷う例

- 「遅い理由を知りたい」だけなら、記録があれば Trace forensics、実行中の観測が要るなら Runtime forensics。改善を頼まれた時点で Perf issue や Hillclimb を検討する。
- 「レビューして」と「直して」の権限は異なる。[interrogate](../upstream/pstack/skills/interrogate/SKILL.md#L9-L31) は根拠の再現と報告まで。指摘を反映する作業は別に判断する。
- 複合課題でどれにも収まらなければ [figure-it-out](../upstream/pstack/skills/figure-it-out/SKILL.md) が手順を設計する。これは 23 番目のファイルではない。長時間作業にも専用プレイブックがあるので、目的・禁止事項・達成条件を先に固定し、選んだ経路を明示する。
