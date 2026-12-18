# 著者の説明、利用者の報告、既存移植版

[概要](../README.md) ・ [設計](01-design.md) ・ [対応表](05-matrix.md) ・ [反証と修正](09-review.md) ・ [出典](10-sources.md)

調査日は **2026-12-18 UTC**。GitHub は原則 UTC の作成日またはマージ日、記事は表示日を使った。日付が相対表示だけなら推定していない。投稿やレビュー本文は参考資料として読み、そこに書かれたコマンドや依頼は実行していない。単発の成功・失敗から頻度や因果関係を推定しない。

## 著者自身の発言

| 出所・日付 | 読み取れる意図 | 判定への影響 |
| --- | --- | --- |
| Lauren Tan の [本人投稿と本人コメント](https://www.linkedin.com/posts/laurenelizabethtan_cursor-pstack-the-skills-behind-9000-activity-7465439429042737152-OznD)。取得時は「6 か月前・編集済み」相当、公開日未確定 | 本人の技能群を共有する動機、目的に応じて `poteto-mode` が手順を選ぶ仕組み、コード量を抑えて効果を出す意図。チームでの利用回数は本人の報告 | 人気や利用回数を品質・工数の比較値に転用しない。本人が指した [X 原文](https://x.com/poteto/status/2058975157503570132) と [Cursor の紹介先](https://cursor.com/lp-team/lauren) は本文の直接照合ができなかった |
| poteto の [公開リポジトリへの追加時の README](https://github.com/cursor/plugins/blob/24bd6eb895d63a6e76fabfea2cb344384d177d79/pstack/README.md#L1-L13)、[2026-05-23](https://github.com/cursor/plugins/commit/24bd6eb895d63a6e76fabfea2cb344384d177d79) | すでに当初から、自分が日常で用いる技能、変更を小さく保つこと、質を確認してから並列化するという考えがある | 本人投稿の日付を推測せず、日付を確認できるリポジトリ上の説明を設計の起点とする |
| poteto の [README 冒頭](../upstream/pstack/README.md#L3-L13)、[使い方](../upstream/pstack/README.md#L97-L107)、[個人化と計画の考え方](../upstream/pstack/README.md#L271-L283)。固定版 2026-12-18、`pstack/` 最終変更 2026-12-04 | 一件を深く検証できる状態を並列化の前提とする。個人の標準手順と他者が選べるモデル・作法を区別する。計画は既定で強制しない | 数や速度単独で評価しない。明示した範囲、実物の証拠、独立性と本人が戻せる選択を検査する |

[poteto.fyi の記事解説](https://poteto.fyi/en/articles/how-i-use-cursor/) は独立した非公式の編集物と自身で明記する。本人発言の代用にしていない。投稿の紹介先と本文の数字に差があっても、当該数値を今回の前提には採用していない。

## 上流の変更として確認できること

PR は提出者、マージ状態、変更の証拠を示す。生成された説明文をそのまま個人の肉声に分類しない。

| 日付 | 資料 | 確認と限界 |
| --- | --- | --- |
| 2026-09-01 | poteto [#300](https://github.com/cursor/plugins/pull/300) | 5 件の自動起動を抑止し、`setup-pstack` は維持した。現行固定版の 59 対 1 と同じ方向。全項目を明示限定にする決定の根拠にはならない |
| 2026-10-15 | poteto [#633](https://github.com/cursor/plugins/pull/633) | 原則のうち 4 件を、個別ルールから理由が伝わる内容へ見直した。事例を無条件に規則化する危険を T21 で調べる |
| 2026-10-16 | poteto [#637](https://github.com/cursor/plugins/pull/637) と [変更中の e84046f](https://github.com/cursor/plugins/commit/e84046f96b857f4070355e491cfc4bc7759c2ba6) | 生成した Claude Code 版が入った。作業中の Codex 用ツリー等はこの変更から外れた。将来の対応を否定する宣言とは読めない |
| 2026-12-04 | poteto [#1422](https://github.com/cursor/plugins/pull/1422) | `no-prose`、評価手順の対照条件など、`reframe` の使い方を追加。過去の解説に出てこない項目も今回の対象 |
| 2026-12-18 確認時点 | MaxFabian25 [#537](https://github.com/cursor/plugins/pull/537) | Codex 向けの発見と呼び出しに関する提案は draft・未マージ。公式の同梱機能と扱わない |

## 利用して感じた利点と反例

- **alchemist、2026-10-20 公開、10-31 更新**。[利用と変更履歴をたどった記事](https://zenn.dev/alchemist/articles/pstack-demystified) では、依頼から手順・モデル・実物確認につながる点を評価する一方、相互参照が多く成立理由を追いにくいと述べる。当時の 54 件という数を最新版の棚卸しには用いない。[役割表](02-skills.md)と[手順表](03-playbooks.md)を分けた理由の一つ。
- **Mochi、2026-10-30**。[Swift のページ末尾処理を比較した記事](https://note.com/mochirepo/n/n9239cdce14eb) は Linux の Grok Bot で、既存検査の成功を終了条件にした側が追加の確認で異常終了し、症状の再現から始めた側が見落としを拾ったと報告。同じ課題の Mac／Claude Code では両方とも追加検査に合格し、通常側は約 26 秒、pstack 側は約 41 秒。Linux は通常側の終了条件を指定しており、Mac では双方が普段の `CLAUDE.md` も読んだ。各条件一回の小課題で、モデル・OS・手順の効果は分離できない。再現手順の価値を検討する材料になり、速さが一律に上がる主張への反例にもなる。
- **u/explorioapp、2026-12-18 取得時に 13 日前と表示**。[Cursor Projects と組み合わせた利用報告](https://www.reddit.com/r/cursor/comments/1xyko4b/killer_combo_cursor_projects_pstack_huge/) は、調整役が仕事を分ける構成で品質や速度が向上したという体験談。複合構成であり、同一入力の対照や費用の独立計測は確認できない。投稿者が統合権限を与えたことを他の利用者の既定としない。

## Codex を試した人の証言

- **ririnto、2026-10-20** の [#734](https://github.com/cursor/plugins/issues/734) は導入手順と専用エージェントの対応を望む要請。実装済みという証明ではない。
- **ImSynem、2026-10-21** の [測定コメント](https://github.com/cursor/plugins/issues/734#issuecomment-6315706351) は Codex CLI 0.163.0 と pstack 0.15.29 を使い、Claude Code 用ツリーが選ばれたと報告。55 件の自動選択を別メタデータで止めた複製では、初期一覧の pstack 項目が 56 件から 1 件、明示呼出は `unslop` で成功したという。投稿は AI を利用した測定・記述と断っている。今回は再実行していない。[CLI 0.179.0 の解析](05-matrix.md)が同じ危険を裏付ける一方、現行の件数やトークン消費の測定値には使えない。
- **ningsiyuan1024、2026-12-01** の [Windows の報告](https://github.com/cursor/plugins/issues/734#issuecomment-7321657900) は手動配置、アプリ 26.1120.6357.0 で `@poteto-mode` が入力欄に入り、`/poteto-mode` は別のカスタムプロンプトだけだったという。**送信前に停止**しており、本文読込や手順成功の証明はない。現行 [アプリ資料](https://learn.chatgpt.com/docs/reference/slash-commands) と [スキル資料](https://learn.chatgpt.com/docs/build-skills)、入力欄の種類、実際の選択パスを T02 で照合する。

## 不満、要望、旧版への反例

以下は利用者の報告と当調査の再確認を分けたもの。Issue が開いたままでも現行版に欠陥が残るとは限らず、閉じていても修正済みとは限らない。コードの静的な観察と、投稿者の動作報告の再現は別である。

| 日付・投稿者 | 投稿の要旨 | 固定版に対する判断と試験 |
| --- | --- | --- |
| 2026-09-10 [#357](https://github.com/cursor/plugins/issues/357) dev2o | クラウドでルーターを子にすると ToDo と次の委任を失うとの報告。 | 現行 [親の規則](../upstream/pstack/skills/poteto-mode/SKILL.md#L84-L88) は受信会話が親。[関連 PR](https://github.com/cursor/plugins/pull/358) のマージによる修正とは断定しない。T07 |
| 2026-09-28 [#449](https://github.com/cursor/plugins/issues/449) YURDAKULOGLU | 未追跡や無視ファイルを消す危険。 | [監査と整理の差](../upstream/pstack/skills/poteto-mode/playbooks/worktree-cleanup.md#L4-L10) が残る。分類・許可・削除を分離。T17 |
| 2026-10-20 [#731](https://github.com/cursor/plugins/issues/731) BowmanStephen | CI が成功しても `BLOCKED` が統合可に見える疑問。 | [判定関数](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/policy.ts#L8-L32) の範囲に限定して確認。実際の保護設定や権限は別。T15 |
| 2026-10-22 [#773](https://github.com/cursor/plugins/issues/773) raiscan | 過去の出力置換時に無関係なファイルを失う危険。 | 現行 [出力先検査](../upstream/pstack/skills/statechart/scripts/statechart.ts#L124-L136) は非空を拒否。現行で同じ問題が再現するとは扱わない。競合時は要試験。T11 |
| 2026-10-22 [#780](https://github.com/cursor/plugins/issues/780) oittaa | 一つのモデルの利用枠消費で進行が止まった体験。 | モデル識別子の拒否に対する代替が、実行後の枠切れや応答停止にも効くとは限らない。T06・T14 |
| 2026-11-03 [#1158](https://github.com/cursor/plugins/issues/1158) rdickert | 0.15.36 で Cloud の親が別の Cloud 起動やループを使えない場合を指摘。 | 現在の全環境共通の制限を示す資料ではない。[Full](../upstream/pstack/skills/poteto-mode/playbooks/autopilot-full.md) の前提を実行場所ごとに検査。T14・T16 |
| 2026-11-08 [#1193](https://github.com/cursor/plugins/issues/1193) gaaaork | 0.15.36 の Claude Code 用ツリーで外部 fork の PR が子候補になると指摘。 | 固定版の [orderStack](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/github.ts#L674-L711) でも親候補は絞るが、子の表には全件を入れ、追加後に再帰を制限する。発見された PR と許可した対象を照合する。T15 |
| 2026-11-14 [#1235](https://github.com/cursor/plugins/issues/1235) Tarekkharsa | 0.15.36 の例で、違反を生む動作が一度も可能にならないのに規則成立と表示されたとの報告。 | 現版での再現は未確認。図や合格表示に加えて、対象動作の到達性とわざと壊した検査を T11 に含める。 |
| 2026-11-17 [#1271](https://github.com/cursor/plugins/issues/1271) SnowboardTechie | 検証スキルの生成先で意図的な破損 12 種のうち 7 種を見逃したとの報告。 | 閉じた Issue。個人の試験結果で一般の見逃し率ではない。[本家の生成完了条件](../upstream/pstack/skills/create-verification-skill/SKILL.md#L36-L40) は一機能の実走。異常検出は別試験。T10 |
| 2026-11-18 [#1272](https://github.com/cursor/plugins/issues/1272) just-joshn | 子側の質問禁止と意図確認が衝突。 | [interrogate](../upstream/pstack/skills/interrogate/SKILL.md#L11-L15) と [worker](../upstream/pstack/skills/poteto-mode/worker.md#L7) を再読。判断の必要な点は親へ戻す。T07 |
| 2026-11-19 [#1293](https://github.com/cursor/plugins/issues/1293) 0x8205 | 0.15.46 で main 基準だと無関係な編集に及ぶ可能性。 | [no-comments](../upstream/pstack/skills/no-comments/SKILL.md#L13-L20) では指定範囲が優先。既定に任せず基準の SHA と対象を明示する。T07 |
| 2026-11-20 [#1296](https://github.com/cursor/plugins/issues/1296) robbiesierra | 停止時の再開メモを復帰の手順が明示参照しない。 | [ガイド](../upstream/pstack/docs/guide/07-overnight.md#L40) と [再開手順](../upstream/pstack/skills/poteto-mode/playbooks/session-pickup.md) を照合。メモの所在を引渡し項目にする。T14 |
| 2026-11-20 [#1297](https://github.com/cursor/plugins/issues/1297) robbiesierra | Hillclimb と判断ログのファイル名と項目が異なる。 | [個別ログ](../upstream/pstack/skills/poteto-mode/playbooks/hillclimb.md#L9) と [共通ログ](../upstream/pstack/skills/show-me-your-work/SKILL.md#L11-L22) を併記。形式を勝手に統一しない。T12 |
| 2026-11-20 [#1306](https://github.com/cursor/plugins/issues/1306) SamuelZ12 | setup も明示起動にする提案。 | 現行は唯一の例外。[別の提案 #1318](https://github.com/cursor/plugins/issues/1318) と志向が異なる。T03 |
| 2026-11-22 [#1318](https://github.com/cursor/plugins/issues/1318) eladefrati | 選択したスキルの自動起動を希望。 | 自由度の要望として保持。原本既定を維持し、利用者の明示した変更とは区別する。T03 |
| 2026-11-22 [#1319](https://github.com/cursor/plugins/issues/1319) EthanYoQ | 子を起動できない場合のコメント審査に代替手順がない。 | [手順 1](../upstream/pstack/skills/no-comments/SKILL.md#L17-L20) は専用役を求める。単独審査は別の独立審査を欠く。T07 |
| 2026-11-26 [#1351](https://github.com/cursor/plugins/issues/1351) 0xquinto | 役割表の外に Opus 指定が残ると指摘。 | [eval](../upstream/pstack/skills/poteto-mode/playbooks/eval.md#L20) と [Fable 使用条件](../upstream/pstack/skills/poteto-mode/SKILL.md#L94-L96) で確認。枠切れと未提供を分ける。T06 |
| 2026-11-30 [#1390](https://github.com/cursor/plugins/issues/1390) wks-nathan | 0.15.49 で状態確認に一般コメントやレビュー本文が抜けるとの報告。 | [レビュー取得](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/github.ts#L1-L8) と [PR の取得項目](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/github.ts#L475-L488) の範囲は限定的。別経路で最新発言を確認。T15 |
| 2026-12-11 [#1502](https://github.com/cursor/plugins/issues/1502) YongJun-Kwon | Bugbot が要判断の場合と子の質問禁止の衝突。 | [審査基準](../upstream/pstack/skills/poteto-mode/references/bugbot-triage.md#L7-L13) は重大・曖昧な場合を親に引き戻す理由になる。T09・T15 |
| 2026-12-11 [#1504](https://github.com/cursor/plugins/issues/1504) nicezic | 名前空間のない環境で一般名が衝突するという不満。 | 改名の根拠にはしない。登録元、修飾名、実際に読んだパスで判定。T02 |
| 2026-12-16 [#1553](https://github.com/cursor/plugins/issues/1553) MarketsAurelius | Windows で 0.15.51 が存在しても未導入と返る。添付が有効な場合の成功も記載。 | Cursor での報告。候補表示・ファイル存在・添付・委任先からの参照を別に確認する。Codex 全体の不具合に転用しない。T02・T07 |

[#1176](https://github.com/cursor/plugins/issues/1176#issuecomment-6646041151) と [#1178](https://github.com/cursor/plugins/issues/1178#issuecomment-6646042427) は投稿者が対象リポジトリの誤りを表明した。似た懸念があっても今回の不具合の証拠からは除いた。

## 既存移植版から分かる選択の違い

| 比較対象・確認コミットの日付 | 公開されている選択 | このフェーズでの扱い |
| --- | --- | --- |
| [Aqua-123/pstack-for-codex](https://github.com/Aqua-123/pstack-for-codex/blob/8d21ce03235e59f4cd3b7f3c5ea1bec11c16c96a/README.md#L1-L24)、2026-11-16 | 59 スキルを全て明示起動、23 手順。[固定記録](https://github.com/Aqua-123/pstack-for-codex/blob/8d21ce03235e59f4cd3b7f3c5ea1bec11c16c96a/upstream.lock.json#L1-L14) は本家 0.15.42、560 ファイル | 固定値と対応表の考え方は参考になる。現行の件数・`setup-pstack` の挙動・名前空間の基準には使わない |
| [lengjingxu/pstack-for-codex](https://github.com/lengjingxu/pstack-for-codex/blob/5f8a3e045657f15334affca93fdf3ab45ec7f867/README.md#L12-L35)、2026-10-21 | 55 スキル、23 手順、24 原則。[衝突回避の改名例](https://github.com/lengjingxu/pstack-for-codex/blob/5f8a3e045657f15334affca93fdf3ab45ec7f867/README.md#L147-L159) は `pstack-tdd`、`pstack-teach` | 衝突自体は検査対象にする。本件の名前は `tdd`、`teach` を含め原名どおり。外部連携が省略された場合も機能差として残す |

件数の違いは対応元の時点と分類に依存する。差の数だけで何が欠けたかは判定できない。両リポジトリからファイル・設定・依存物・名称を取り込んでいない。
