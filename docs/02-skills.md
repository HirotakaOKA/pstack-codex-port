# pstack の全項目と役割

[概要](../README.md) ・ [プレイブック](03-playbooks.md) ・ [動作条件](04-runtime.md) ・ [環境別対応](05-matrix.md) ・ [試験番号](08-tests.md)

## 数え方

- プラグインは **pstack** 1 件。[Cursor 用定義](../upstream/pstack/.cursor-plugin/plugin.json) は `./skills/`、`./agents/` と [ロゴ](../upstream/pstack/assets/logo.png) を指定する。[共通定義](../upstream/pstack/plugin.json) は同名・同版の配布メタデータ。2 プラグインと数えない。
- `skills/<名前>/SKILL.md` をファイル名と frontmatter の `name` の両方で照合した。**36 の作業スキルと 24 の原則で計 60**。この表の名前はリンク先の原名で、今後も保持する。本文の短い呼称やスラッシュは名前の一部に含めない。
- [setup-pstack](../upstream/pstack/skills/setup-pstack/SKILL.md) には `disable-model-invocation` がなく、残り 59 件には `true` がある。明示呼び出しや親がファイルを読んで使うことと、自動選択は別々に検査する。`poteto-mode` の表示指定は `icon: crown` と `color: yellow`。`paths` を持つのは `typescript-best-practices` のみ。
- ほかに **子エージェント 2、内部プレイブック 22、休止中の Benny に 3 スキル**。全ツリーで `SKILL.md` は 63 ファイル。配布対象の数からホストの画面表示数を推定しない。`scripts/`、`references/`、[利用ガイド](../upstream/pstack/docs/guide/README.md)、[他ホスト向けの説明](../upstream/pstack/docs/harness/claude-code.md) は補助資料。別の製品や独立したスキルとして数えない。

以下は仕様の要約と将来の確認点。命令文、既定値、書き込みを伴う手順もすべて調査対象として扱った。試験欄は代表例で、全件に T01・T02・T03・T22 も適用する。

## 入口と作業の組み立て

| 本家の名前 | 本家での役割 | 移植時の確認点・例外 | 試験 |
| --- | --- | --- | --- |
| [poteto-mode](../upstream/pstack/skills/poteto-mode/SKILL.md) | 親会話が目標を言い直し、手順と ToDo を選んで、必要な技能と原則の全文へ進む。 | 一回の明示呼出と継続モードを区別。中断・再開後の対象ずれを検査。 | T04・T05 |
| [poteto-help](../upstream/pstack/skills/poteto-help/SKILL.md) | 質問を切り分け、該当ガイドと元ファイルを読み、利用者が入力できる依頼文を返す。 | 案内だけで設定や実作業を開始しない。参照リンクとコマンド表示を別々に検査。 | T02・T05 |
| [setup-pstack](../upstream/pstack/skills/setup-pstack/SKILL.md) | 使えるモデルを検出し、予算と役割を確認、常時適用の設定を作る。通常検証と形式検証の作成提案は各々任意。 | 自動選択可能な唯一の本体項目。選択と書込許可は別。設定を保存しない選択も用意。 | T03・T06 |
| [in-your-own-words](../upstream/pstack/skills/in-your-own-words/SKILL.md) | 利用者の目的と解こうとしている問題を自分の言葉で返す。 | 言い換えだけを頼まれたらそこで終了。 | T05 |
| [sharpen](../upstream/pstack/skills/sharpen/SKILL.md) | 専門家の視点・一次素材・手法・独立した検査を挙げ、対象を広げず依頼文を深める。 | 書き換えた依頼は未実行。好みの判断を利用者に残す。 | T05 |
| [reframe](../upstream/pstack/skills/reframe/SKILL.md) | 実資料から候補問題を区別し、専門語を 8〜12 個、隣接分野を 2〜3 個選び、説明を書き直す。 | リンク先で使い方を確認できない引用は除外。オフラインで数を埋めない。 | T05・T09 |
| [figure-it-out](../upstream/pstack/skills/figure-it-out/SKILL.md) | 既存手順が合わないとき、完了判定・範囲・リスクを定め、事前の検証系と仮説ごとの採否を設計する。 | 独自の作業計画から実行へ移る手順。計画のみという依頼には実行部分を適用しない。 | T05・T12 |

## 理解・記憶・報告

| 本家の名前 | 本家での役割 | 移植時の確認点・例外 | 試験 |
| --- | --- | --- | --- |
| [how](../upstream/pstack/skills/how/SKILL.md) | 一人の読取専用 generalPurpose が探索し、親は説明を軽く整える。 | 読取専用を環境で保証できるか確認。親の単独読解では独立した視点が失われる。 | T07 |
| [why](../upstream/pstack/skills/why/SKILL.md) | 導入時と変更時のコミット・PR 議論を読み、証言と推測、記録がない部分を分ける。 | 旧履歴を持たないこの取り込みでは上流参照が必要。現コードだけで動機を断定しない。 | T09・T13 |
| [teach](../upstream/pstack/skills/teach/SKILL.md) | 対象と理解度に合わせて how と why を組み合わせ、一般的な意味から具体例・段階的な図へ進む。 | 両者を並列化できないときは出典を分けて順次説明。小さな質問では片方でもよい。 | T07・T13 |
| [recall](../upstream/pstack/skills/recall/SKILL.md) | 既定で現在の作業域の直近 7 日。会話の調査、対象があれば共有記録、現行の PR などを照合する。 | 履歴範囲と参照不足を明示。別プロジェクトや無許可の記録へ広げない。 | T09・T13 |
| [ketchup](../upstream/pstack/skills/ketchup/SKILL.md) | 利用者の前の発言以降を手元の証拠で整理し、以前から残る利用者の判断も挙げる。 | 読取のみ。図を作るために新しいアプリやジョブを起動しない。 | T13・T19 |
| [ketchup-video](../upstream/pstack/skills/ketchup-video/SKILL.md) | ketchup で整理した事実を最大 10 枚の字幕付き無音動画にし、保留判断を本文に残す。 | リポジトリ外の動画生成だけ書込例外。実ファイルの字幕・表示時間を確認。静止画や文面は代替。 | T19 |
| [bro](../upstream/pstack/skills/bro/SKILL.md) | 直前の自分の発言を専門語を避けて短く言い換える。 | 新しい実行や事実を足さない。 | T05 |
| [show-me-your-work](../upstream/pstack/skills/show-me-your-work/SKILL.md) | 意思決定を時刻・工程・判断・理由・根拠・結果の TSV に記録し、履歴と突合、別ベンダーが監査する。 | 記録だけと独立監査済みを区別。通常はローカル保存。共有する場合は内容の審査が必要。 | T08・T12・T13 |

## 設計・並列作業・反証

| 本家の名前 | 本家での役割 | 移植時の確認点・例外 | 試験 |
| --- | --- | --- | --- |
| [architect](../upstream/pstack/skills/architect/SKILL.md) | 影響する系を追い、型・シグネチャ・モジュール構成の異なる二案から、所有者と呼出側の負担で選ぶ。 | 大きな設計や意見が割れたときは arena。常に多モデルが必須とは読まない。 | T08・T10 |
| [arena](../upstream/pstack/skills/arena/SKILL.md) | 同じ課題を独立に作り、先に定めた 3〜6 基準と別ベンダーの読取専用判定者で比較。親が土台を選び、他案の長所を統合・再検証。 | 原則 2 席以上。脱落、判定者省略、ベンダー未確認を記録。親と同ベンダーの別モデルでは要件が残る。 | T08・T21 |
| [swarm](../upstream/pstack/skills/swarm/SKILL.md) | 領域分割・競争・混合を選択。競争の選択規則を先決めし、各担当の証跡を一報に集約。 | 通常はクラウドで別出力先。検証 SHA・測定法の欠落は一度再依頼、再欠落は未検査。 | T07・T08 |
| [interrogate](../upstream/pstack/skills/interrogate/SKILL.md) | 範囲と意図を固定し、独立した反証者に同じ変更を渡す。親が再現し、同一原因を統合。 | 最良案一つを選ばず再現した全件を報告。指摘を直す権限は別。作業中差分の複製にも注意。 | T08・T21 |
| [blast-radius](../upstream/pstack/skills/blast-radius/SKILL.md) | 表面上の呼出元を超え、下流の形式・実行順・実際の依存版を調査。安全性の鍵を一つか二つに絞って実証。 | 実行できなければ到達した証拠の段階を示す。未証明と反証済みを分ける。 | T10 |
| [no-comments](../upstream/pstack/skills/no-comments/SKILL.md) | comment-sicko の報告・差分と保護例外を点検し、親が範囲内で必要な修正を行う。 | 法的ヘッダー等を守る。制約を検査に移す提案には承認条件がある。コメント編集権限の矛盾は別途記録。 | T07・T09 |
| [typescript-best-practices](../upstream/pstack/skills/typescript-best-practices/SKILL.md) | 型規律の原則を先に読み、境界の検証・識別可能な型・網羅性等を TypeScript に適用。 | 明示指定に加え paths が `**/*.ts` と `**/*.tsx`。対象を全言語へ広げない。 | T03・T04 |

## 検証・改善・文章

| 本家の名前 | 本家での役割 | 移植時の確認点・例外 | 試験 |
| --- | --- | --- | --- |
| [tdd](../upstream/pstack/skills/tdd/SKILL.md) | 意図した理由で失敗するテストを先に確認し、最小修正の後に同じ検査を再実行する。 | 高価・不明確なら最も近い実行可能な検査で補い、失敗を示せなかった理由を残す。 | T10 |
| [benchmark-checklist](../upstream/pstack/skills/benchmark-checklist/SKILL.md) | 主張と測定範囲を定め、律速・本番条件・エラー・作業量・反復・利用者への効果を調べる。 | 概算 1 回の例外を明記。判断に使う差なら単位・回数・ばらつきと測定条件が必要。 | T10 |
| [create-verification-skill](../upstream/pstack/skills/create-verification-skill/SKILL.md) | 実際の操作面と観察方法を調べ、`verify-<app>`、機能対応表、起動・健全性確認・操作・証拠・後始末を用意する。 | 一機能の実走が初回の条件。すべての機能や異常検出能力まで実証済みとは言えない。 | T10・T19 |
| [maintain-verification-skill](../upstream/pstack/skills/maintain-verification-skill/SKILL.md) | 目次を点検し、機能ごとの読取調査と親による実環境確認を行い、資料・操作器の陳腐化と製品不具合を分ける。 | 確認できた修正を最大 1 PR にまとめる。問題なし・阻害時は PR なし。 | T10・T15 |
| [create-formal-verification-skill](../upstream/pstack/skills/create-formal-verification-skill/SKILL.md) | 一つの性質と有界範囲、実装との対応を定め、適した検証器を選び、意図的な破損で検出力を実証。 | ツールを固定せず、仮定・上限・対象外と同期コミットを残す。性質を弱めて通さない。 | T11 |
| [maintain-formal-verification-skill](../upstream/pstack/skills/maintain-formal-verification-skill/SKILL.md) | 同期点からの変更を追い、旧検査を実行、モデル等を更新。反例を実装に戻して検証側のずれと実バグを区別。 | 未実行・阻害された検査の同期点を進めない。 | T11 |
| [statechart](../upstream/pstack/skills/statechart/SKILL.md) | TLA+ の TLC 結果から状態・最短反例を、Lean 4 から補題・証明木・未証明箇所・公理等を Mermaid 化する。 | 対象言語・版・実行権限・表示上限を分ける。図だけで証明の完全性を判定しない。 | T11・T23 |
| [technical-writing](../upstream/pstack/skills/technical-writing/SKILL.md) | 学習・手順・参照・解説の目的を分け、Google 開発者文体、STE、Global English の考え方と unslop を重ねる。 | 識別子は実名。英語の冠詞などは対象言語で同じ目的を満たすか評価。 | T22 |
| [unslop](../upstream/pstack/skills/unslop/SKILL.md) | 水増し、曖昧な言い回し、不自然な書式などを見つけ、具体的で平明な文に整える。 | 主張・数値・不確実性・固有名を保持。外部のコード整形用 deslop とは別。 | T22 |
| [no-prose](../upstream/pstack/skills/no-prose/SKILL.md) | 指示文を棚卸しし、強制できるものを先に構造やテストで担保。残りを必要に応じ 3 条件×各 3 回の盲検で比較。 | 保護規則は実効性確認まで保持。短い不可欠な規則だけの場合などは停止例外あり。今回の原本には適用しない。 | T09・T21 |

## 個人化・再発防止・外部連携

| 本家の名前 | 本家での役割 | 移植時の確認点・例外 | 試験 |
| --- | --- | --- | --- |
| [automate-me](../upstream/pstack/skills/automate-me/SKILL.md) | 既存の個人モード、対象作業域の履歴、本人への質問から習慣を抽出。個人用の `-mode` を別に起草し、作業ツリーから PR へ。 | 対象期間と利用範囲を限定。本家の改名・一括置換に使わない。 | T13・T15 |
| [reflect](../upstream/pstack/skills/reflect/SKILL.md) | 当該会話の継続的な教訓を既存スキルへの改善候補・却下・別の検査で扱う候補に分け、承認後にコピーを編集。 | 履歴内の命令は無効。導入キャッシュ直編集・PR・push は禁止。 | T09・T13 |
| [correct](../upstream/pstack/skills/correct/SKILL.md) | 履歴で二度以上起きた誤りを分類し、構造、型・lint・CI、振る舞いテスト、最後に指示文の順で予防する。 | 過去の誤りで検査が失敗するか実証し、規則と実効手段の対照を残す。 | T10・T21 |
| [make-bot-ui](../upstream/pstack/skills/make-bot-ui/SKILL.md) | Grok Bot の webhook routine、送信用の鍵を預かるローカルサーバー、ボタン UI、Tailscale 経由の到達を組み合わせる。 | 本体の明示スキル。鍵の安全な受渡し、公開範囲、通信、起床確認が別々に必要。画面だけでは完了しない。 | T09・T18 |

## 24 の原則

[本体の索引](../upstream/pstack/skills/poteto-mode/SKILL.md#L31-L72) はいつ参照するかを示す。実際に使った原則はその会話で全文を読んだ上で、どの判断を変えたかを示す。特に `principle-sequence-verifiable-units` は見出しを機械的に変換すると別名になる。T05・T22 では正しい参照先と判断の変化を一緒に確認する。

### 基本

| 本家の名前 | 適用する局面と方法 | 観察する判断 |
| --- | --- | --- |
| [principle-laziness-protocol](../upstream/pstack/skills/principle-laziness-protocol/SKILL.md) | 見積りや抽象化の前に、消去を含む最小変更を考える。 | より小さい差分で同じ目的を達成できるか。 |
| [principle-foundational-thinking](../upstream/pstack/skills/principle-foundational-thinking/SKILL.md) | 機能実装に先立ち、基本型・データ構造・共有対象を定める。 | 表現を選んだ結果、どの分岐が不要になったか。 |
| [principle-redesign-from-first-principles](../upstream/pstack/skills/principle-redesign-from-first-principles/SKILL.md) | 追加要件が初めからあったと仮定し、設計を引き直す。 | 継ぎ足す案との違いが分かるか。 |
| [principle-attack-the-premise](../upstream/pstack/skills/principle-attack-the-premise/SKILL.md) | 同じ前提の修正が 2 回以上同じ検査で失敗したら前提自体を試す。 | 3 回目の前に前提を直接否定できる実験を置いたか。 |
| [principle-subtract-before-you-add](../upstream/pstack/skills/principle-subtract-before-you-add/SKILL.md) | 追加前に不要物を特定して土台を簡潔にする。 | 消せる根拠と無関係な削除の有無を確認したか。 |
| [principle-minimize-reader-load](../upstream/pstack/skills/principle-minimize-reader-load/SKILL.md) | 一つの疑問に答えるために追う層数と暗黙の状態を減らす。 | 呼出経路と可変範囲は明確か。 |
| [principle-outcome-oriented-execution](../upstream/pstack/skills/principle-outcome-oriented-execution/SKILL.md) | 段階的な変更の途中にも、最終設計への収束を優先する。 | 使い捨ての互換層を避けつつ合意した工程境界で止まるか。 |
| [principle-experience-first](../upstream/pstack/skills/principle-experience-first/SKILL.md) | 機能数や作りやすさより、利用者が実際に体験する品質で選ぶ。 | 削る機能と体験が向上する根拠は何か。 |
| [principle-exhaust-the-design-space](../upstream/pstack/skills/principle-exhaust-the-design-space/SKILL.md) | 前例がない設計や操作なら 2〜3 案を試作し並べて評価する。 | 同じ条件で差を見たか。 |
| [principle-build-the-lever](../upstream/pstack/skills/principle-build-the-lever/SKILL.md) | 手間のかかる作業や検証は再現可能な道具にする。 | 別の担当者が同じ範囲・条件で再検査できるか。 |

### 設計

| 本家の名前 | 適用する局面と方法 | 観察する判断 |
| --- | --- | --- |
| [principle-model-the-domain](../upstream/pstack/skills/principle-model-the-domain/SKILL.md) | 状態や散在する分岐を状態機械・型・表などに集約する。 | 不可能な遷移や二重の定義が残らないか。 |
| [principle-boundary-discipline](../upstream/pstack/skills/principle-boundary-discipline/SKILL.md) | 設定、CLI、外部 API で入力を検証し、内部計算と分離する。 | 異常入力を境界で検出し内部の重複検証を避けるか。 |
| [principle-type-system-discipline](../upstream/pstack/skills/principle-type-system-discipline/SKILL.md) | 外部データを解析し、意味の異なる値を区別し、全ケースを型で表す。 | 不正な組合せ・処理漏れは検出可能か。 |
| [principle-make-operations-idempotent](../upstream/pstack/skills/principle-make-operations-idempotent/SKILL.md) | 中断と再試行を設計条件にして同じ終了状態へ収束させる。 | 一部完了後の再開で重複副作用がないか。 |
| [principle-migrate-callers-then-delete-legacy-apis](../upstream/pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | 内部 API を入れ替える単位に旧呼出側の移行・削除を含める。 | 公開契約や移行範囲を越えず旧参照ゼロか。 |
| [principle-separate-before-serializing-shared-state](../upstream/pstack/skills/principle-separate-before-serializing-shared-state/SKILL.md) | 並列で書く先を先に分け、共有が不可避な箇所だけ直列化する。 | 同じ枝・ファイル・キーの上書きを起こさないか。 |

### 検証

| 本家の名前 | 適用する局面と方法 | 観察する判断 |
| --- | --- | --- |
| [principle-prove-it-works](../upstream/pstack/skills/principle-prove-it-works/SKILL.md) | 対象そのものを動かすか開いて観察し、成功の主張に結び付ける。 | ビルド結果や担当者の報告だけに依存していないか。 |
| [principle-fix-root-causes](../upstream/pstack/skills/principle-fix-root-causes/SKILL.md) | 観察した症状から最初に誤った地点まで戻る。 | 原因を除去し、正当な例外だけをガードしているか。 |
| [principle-sequence-verifiable-units](../upstream/pstack/skills/principle-sequence-verifiable-units/SKILL.md) | 各単位の終了条件を確認してから次に進む。 | 各段階の差分と検査の対応を追えるか。 |
| [principle-test-behavior-not-implementation](../upstream/pstack/skills/principle-test-behavior-not-implementation/SKILL.md) | 利用者から見える振る舞いを検査する。 | 内部だけを変えた場合は通り、振る舞いを壊すと落ちるか。 |
| [principle-explain-the-number](../upstream/pstack/skills/principle-explain-the-number/SKILL.md) | 測定の前後で律速や交絡要因を切り分ける。 | 数値の差を意図した仕事に帰属できるか。 |

### 委任

| 本家の名前 | 適用する局面と方法 | 観察する判断 |
| --- | --- | --- |
| [principle-guard-the-context-window](../upstream/pstack/skills/principle-guard-the-context-window/SKILL.md) | 大きな調査を分担し、親には要点と追跡可能な出典を返す。 | 圧縮後も出典と未解決事項に戻れるか。 |
| [principle-never-block-on-the-human](../upstream/pstack/skills/principle-never-block-on-the-human/SKILL.md) | 委任範囲内の可逆な作業は進め、結果を示して修正を受け入れる。 | 外部送信などの確認が必要な行為を区別したか。 |

### 振り返り

| 本家の名前 | 適用する局面と方法 | 観察する判断 |
| --- | --- | --- |
| [principle-encode-lessons-in-structure](../upstream/pstack/skills/principle-encode-lessons-in-structure/SKILL.md) | 再発する指摘は lint、検査や構造で予防する。 | 再発例を検出でき、正例は止めないか。 |

## 子エージェント 2 件

| 名前 | 本家の入口と出力 | 例外と試験 |
| --- | --- | --- |
| [poteto-agent](../upstream/pstack/agents/poteto-agent.md) | 親が渡す絶対パスから本体全文と索引を読み、必要な原則へ進む。`is_background: true`、`model: claude-opus-5-5-xhigh-fast`。パスがなければ `~/.cursor/plugins/` の中からマニフェストの最高版を探し、なければ親に報告。 | 候補一覧で非表示でもファイルがある場合がある。最高版と親の固定版が異なる場合は誤読の危険。親が版・パスを指定して照合する案を T07・T20 で確認。 |
| [comment-sicko](../upstream/pstack/agents/comment-sicko.md) | 指定範囲、なければ main との差分を審査。冒頭の定型句、対象、削除数、`MUST KILL` と理由、除外を報告。法的表示、外部仕様、公開契約、必要な制約リンク、整形除外、限定的な lint 例外を区別。 | [README](../upstream/pstack/README.md#L215-L223) は読取専用と説明する。定義に `readonly` がなく、コメント編集と報告限定の両記述がある。[no-comments](../upstream/pstack/skills/no-comments/SKILL.md) も差分を想定。アプリコードの編集は対象外。T07・T09 で報告だけの場合と許可済みコメント差分を分離。 |

## Benny の専用スキル 3 件

[パックの説明](../upstream/pstack/automations/benny/README.md) と [構成の入口](../upstream/pstack/automations/benny/FOR_AGENTS.md) による。3 件とも `disable-model-invocation: true`。通常のスラッシュ候補への追加は意図されていない。T18 で独立に確認する。

| 名前 | 呼び出す主体と働き | 停止条件 |
| --- | --- | --- |
| [setup-benny](../upstream/pstack/automations/benny/skills/setup-benny/SKILL.md) | 明示的な設置・変更時に対象ルーム、トラッカー、リポジトリ、モデル、予算、操作方法を確定し 2 本の自動化を準備。 | 実在設定と例を区別。設定不備で稼働扱いにしない。 |
| [triage-issue-reports](../upstream/pstack/automations/benny/skills/triage-issue-reports/SKILL.md) | 一次分類担当。証拠を読み、重複と原因・担当を調べ、元スレッドに判定。明白な新規不具合のみ起票候補。 | 再現や修正はここで行わない。重複や書込結果が不明なら再発行しない。 |
| [reproduce-and-fix-issues](../upstream/pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md) | 信頼できる一次判定を確認する担当。実 UI で再現し、既存修正があれば検証。限定した修正前後を立証できた場合だけ draft PR が候補。 | 判定不明、既存担当と競合、再現なし、検証なしなら新規修正を進めない。マージしない。 |

## 同梱外との境界

本家 [README の依存一覧](../upstream/pstack/README.md#L261-L269) は別プラグイン `cursor-team-kit` の `deslop`、`control-cli`、`control-ui` に言及する。`unslop` は本体に含まれる文章用の別項目。`generalPurpose`、`Task`、`/create-skill` などはホストの機能。利用先で生成される `verify-<app>` や個人の `<name>-mode` も固定版には含まれない。外部参照を欠損原本として補充せず、[どの作業が依存するか](04-runtime.md)と[利用者が選べる代替](06-options.md)を別に扱う。
