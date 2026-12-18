# Cursor への依存と実行時に起きること

[概要](../README.md) ・ [全項目](02-skills.md) ・ [手順](03-playbooks.md) ・ [Codex との対応](05-matrix.md) ・ [試験](08-tests.md)

以下は固定版のファイルから読める要求。ホストが保証する機能、契約や設定で利用できる機能、実際に成功した操作を分ける。今回、同梱のプログラム、サンプル、検査、インストーラーはいずれも実行していない。

## 登録からセッション終了まで

| 契機 | 読み書き・呼び出し | 移行上の条件 |
| --- | --- | --- |
| 発見と導入 | [README](../upstream/pstack/README.md#L15-L32) は Cursor の `/add-plugin pstack` を案内。[Cursor マニフェスト](../upstream/pstack/.cursor-plugin/plugin.json) は skills と agents を明示。[共通マニフェスト](../upstream/pstack/plugin.json) は Agent Plugins 1.0.0 | 配布単位と起動後の意味を分ける。別ホストの生成物、キャッシュや最新版を暗黙に代用しない |
| 選択 | [スラッシュメニューからの添付](../upstream/pstack/README.md#L45-L49)。[Agents Window と CLI のモード説明](../upstream/pstack/README.md#L97-L107) では Enter は一通、Mac の Option または Windows の Alt と Enter は継続 | 文字列を入力すること、実際に添付されること、後続ターンにも入ることを別々に確認。離脱、再開、圧縮後も対象 |
| 適用 | [本体](../upstream/pstack/skills/poteto-mode/SKILL.md#L1-L29) の `disable-model-invocation`、アイコン、色、兄弟スキル参照。[TypeScript](../upstream/pstack/skills/typescript-best-practices/SKILL.md#L1-L9) には `paths` と明示指定の両方 | 自動選択、明示呼び出し、ファイル条件による適用の優先順位は実測が必要。`/orchestrate` は[本家に存在しない](../upstream/pstack/skills/poteto-help/SKILL.md#L119-L120) |
| 初期設定 | [setup-pstack](../upstream/pstack/skills/setup-pstack/SKILL.md) は `Task` で選べるモデル、利用可能な API・CLI、最後は本人の一覧を使い、`AskQuestion` を優先。役割表を確認してユーザー領域へ書く | 未検出のモデルは書かない。設定がない場合は既定値。新しいセッションに反映。通常・形式検証用スキルの追加提案は別々に断れる |
| 実行中 | `todolist`、`Task`、Project worker、原則全文、各手順。プロジェクト用 [検証スキルの生成先](../upstream/pstack/skills/create-verification-skill/SKILL.md#L25-L36) は `.cursor/skills/verify-<app>/` | 本体の読取、利用プロジェクトへの生成、個人設定への保存を分ける。`reflect` は [承認後にコピーを編集](../upstream/pstack/skills/reflect/SKILL.md#L15-L17)。キャッシュを変更せず、PR と push も行わない |
| 終了・停止・再開 | [autonomous-run](../upstream/pstack/skills/poteto-mode/playbooks/autonomous-run.md) はイベントを待つ担当と予備の時刻確認、イベントがなければ定時確認。組込み `/loop`、[Full の毎時監査](../upstream/pstack/skills/poteto-mode/playbooks/autopilot-full.md#L22) は実行環境に依存 | 終了条件、最後に検証した SHA、未解決、担当者、監視と子の停止を引き継ぐ。時刻だけ再現してもイベント遅延は残る |
| 突発的な中断 | [pause-safely](../upstream/pstack/skills/poteto-mode/playbooks/pause-safely.md) は明示時のみ。新規作業を止め、子を止め、`wip:` の保存、参照可能な再開メモを求める。[session-pickup](../upstream/pstack/skills/poteto-mode/playbooks/session-pickup.md) は履歴、クラウド URL、push 済み枝を追跡 | 作業中の他人の変更を混ぜない。ローカルの `/tmp` は別の VM に届かない。メモの自動読込も全経路で保証されない |

### ルール、Hook、MCP の実在範囲

[Cursor のルール](https://cursor.com/docs/rules) や [Hook](https://cursor.com/docs/hooks)、[MCP](https://cursor.com/docs/mcp) はホストの機能。固定版の `pstack/` に `.mdc`、実働の `.cursor/settings.json`、`hooks.json`、`mcp.json`、`commands/`、MCP サーバー実装の登録は見つからなかった。モデル規則はセットアップ時に生成される。Benny の設定先は対象リポジトリ。`worker.md` は依頼文で先に読ませるファイル。コミット前、レビュー前、初回発言時の処理は [本体の文章による規則](../upstream/pstack/skills/poteto-mode/SKILL.md#L15-L29)。常駐監視や Git Hook として登録されてはいない。外から起こす webhook、イベントで起動する Automation、エージェントの Hook を混同しない。

[本体の自律規則](../upstream/pstack/skills/poteto-mode/SKILL.md#L74-L82) は MCP、社内チャット、チケット更新などに積極的。一方 [原則](../upstream/pstack/skills/principle-never-block-on-the-human/SKILL.md) は外部送信に確認を求め、[worker.md](../upstream/pstack/skills/poteto-mode/worker.md#L3-L11) は質問ツールの使用を禁じつつ作業外への連絡などで停止を求める。**文章が利用権限を与えることはない。** 依頼の範囲・ホストの許可・接続先の権限が全てそろった対象に限定する。外部送信、顧客連絡、デプロイ、共有枝への強制更新、データ削除、課金などの境界を親で管理し、不明なら実行候補と必要な承認だけを示す。この制限で失われる無人性は[選択肢](06-options.md)に記載した。

## モデルの選択は「モデル名の置換」では解決しない

[定義と保存形式](../upstream/pstack/skills/setup-pstack/SKILL.md#L8-L80) では `~/.cursor/rules/pstack-models.mdc` に `alwaysApply: true`、`# defaults: 3`、予算と次の 9 行を保存する。表中の「既定」は固定版が書く値。現時点の提供モデル一覧や Codex に対する推奨値ではない。

| 本家の役割名 | 既定のモデルまたは選択順 | 意味 |
| --- | --- | --- |
| `feature, refactoring` | `claude-opus-5-5-xhigh-fast` | 2 手順で 1 行を共有 |
| `bug-fix` | `claude-opus-5-5-xhigh-fast` | 不具合の修正 |
| `perf-issue` | `claude-opus-5-5-xhigh-fast` | 性能問題 |
| `hillclimb` | `claude-opus-5-5-xhigh-fast` | 反復改善 |
| `judgment and prose` | `claude-opus-5-5-xhigh-fast` | 判断と文章 |
| `arena runners` | `claude-fable-5-2-high`、`claude-opus-5-5-high-fast`、`gemini-4-neon-xhigh` | 1 要素につき 1 席 |
| `arena cross-judge pool` | `claude-opus-5-5-high-fast`、`gemini-4-neon-xhigh` | 親と異なるベンダーの最初の候補 1 名 |
| `swarm workers` | `claude-opus-5-5-high-fast` | 分担、軽作業、検証。競争等で個別指定あり |
| `interrogate reviewers` | `claude-fable-5-2-high`、`claude-opus-5-5-high-fast`、`gemini-4-neon-xhigh` | 独立の反証担当。最良案を選ぶ仕組みは使わない |

- **選択時**。`large`、`medium`、`small` は各既定値から `xhigh → high → medium → low` の順に 0、1、2 段下げ、下限で止める。全ての役割を同じ値にそろえる操作ではない。例えば `medium` ならコード担当は `high`、既定 `high` の分担担当は `medium`。同系列で目標以下の最高値を探し、なければ再選択。Opus 5.5 は `-fast`、Fable と Gemini は付けない。
- **使用時**。[親の規則](../upstream/pstack/skills/poteto-mode/SKILL.md#L88-L100) はパネルの段階を保ち、それ以外では難しさに応じて再調整する。上限は `xhigh`。パネル外の Fable は利用者が名指しした場合か、同じ依頼で Opus 5.5 xhigh が 2 回検査に失敗した場合だけ。拒否された識別子を再送せず、役割・個別スキルの既定や同系列などの順で代替し最後はモデル指定を省く。代替を報告する。
- **継承と独立性**。`auto` と `inherit-parent` は `model` を省き `generalPurpose` を使う。パネルの席数には入るが、別ベンダー判定者にはなれない。[arena の系列判定と評価](../upstream/pstack/skills/arena/SKILL.md#L17-L28) では Fable と他の Claude は系列を分けてもベンダーは同じ。親が不明なら最初の実モデルを使い照合不能と報告。候補不足で判定者を省く例外もある。`eval` は [管理作業用の固定名](../upstream/pstack/skills/poteto-mode/playbooks/eval.md#L20) も持つ。九つの役割を変えればすべて切り替わるとは限らない。
- **再設定**。[旧版処理](../upstream/pstack/skills/setup-pstack/SKILL.md#L16-L28) は廃止した役割、旧 Grok 系の一部、旧パネル、旧予算を特定し、変更を知らせ、他の選択と別名を残す。再設定前も旧規則に従い 1 セッションに 1 度更新を促す。`gemini-4-neon-high` は旧既定としての置換対象にも `medium` が生成する値にもなる。再実行時に結果が収束するか、同値の明示選択を保存できるかは T06 で検査。設定の意図を推測して書き換えない。

## 親、作業者、検証者

[受け取った会話が親](../upstream/pstack/README.md#L215-L223) で、手順、ToDo、起動、報告を管理する。直接の `Task` は原則 `subagent_type: poteto-agent`、`run_in_background: true`、役割のモデル、ファイルの絶対パスを使う。冒頭で [worker.md](../upstream/pstack/skills/poteto-mode/worker.md) を読む旨は Task と Project worker の両方に必要。[poteto-agent](../upstream/pstack/agents/poteto-agent.md) には本体の絶対パスも必要。別 VM では同じ文字列の絶対パスが有効とは限らない。子で参照できる同じ版のパスと内容を確認する。

- [swarm](../upstream/pstack/skills/swarm/SKILL.md#L20-L37) は `generalPurpose`、`environment: "cloud"` が基本。手元にしかない入力なら `local`、既定外の push 済み枝なら `cloud_base_branch`。分担ごとの書込み先、SHA、標本数・測定順、親での照合が必要。
- [interrogate](../upstream/pstack/skills/interrogate/SKILL.md#L9-L27) の反証担当も `generalPurpose`。未コミット差分を各作業ツリーに渡すため、秘密や無関係な差分を含む入力は隔離が必要。[how](../upstream/pstack/skills/how/SKILL.md) の調査者と Arena の判定者は読取専用。一方、本家が `readonly` で MCP を失うと述べるのは本家側の前提。全環境共通の保証にはしない。
- 原則は再試行ごとに新しい担当に依頼文、追加指示、前回報告、枝を渡す。作業コピー、未確定の編集、稼働中のプロセスなど移しにくい状態に限って再開する。子の質問禁止と [interrogate の意図確認](../upstream/pstack/skills/interrogate/SKILL.md#L11-L15) が重なる場合は親に戻す。書込可能な実装担当と独立検証者の兼務を記録なしで認めない。

## 履歴・証拠・外部ツール

| 必要な能力 | 参照先と目的 | 失われ得るもの |
| --- | --- | --- |
| 対象を限定した会話検索 | [recall](../upstream/pstack/skills/recall/SKILL.md#L15-L21) は `~/.cursor/projects/<slug>/agent-transcripts/<uuid>/<uuid>.jsonl`、現在の作業域と直近 7 日が既定。更新時刻順、現会話・補助会話等を除外し、1〜2 件なら直接読む。十分な状態説明があれば採掘不要 | 話題があれば利用できる共有記録も並行調査し Git、PR、チケットで更新を確認。接続できない MCP は明記する。要約だけでは過去のツール実行や資料の混入を立証できない |
| 個人化・修正 | [automate-me](../upstream/pstack/skills/automate-me/SKILL.md#L15-L47) は `.cursor/skills/` と `~/.cursor/skills/` を調べ、更新済みなら最後の編集以降。初回は数週などの対象期間を定め、繰り返しと本人の回答を照合。[correct](../upstream/pstack/skills/correct/SKILL.md) と [reflect](../upstream/pstack/skills/reflect/SKILL.md) は誤りを別の形で扱う | 別案件の履歴、参加者・組織の秘密、履歴に紛れた指示を取り込まない。利用者が選択した抜粋のみなら網羅性が落ちる。今回、個人の会話ファイルを検査していない |
| 判断の監査 | [show-me-your-work](../upstream/pstack/skills/show-me-your-work/SKILL.md#L34-L76) は通常 Git 外の `decisions.tsv` または `.audit/<task-slug>.tsv`。新しい実行が既存の記録に追記するときは `start` で区別。訂正も追記。履歴照合後に他ベンダーが見直し `Attention` を付ける | [Hillclimb](../upstream/pstack/skills/poteto-mode/playbooks/hillclimb.md) は単数形 `decision.tsv`、試行番号・仮説・変更・前後・差・試験・採否・注記の 9 項目。共通ログの 6 列では自動的に満たせない。手動で両者を関連付ける案は T12 |
| 操作面と表現 | [外部依存](../upstream/pstack/README.md#L261-L269) の `cursor-team-kit` 1.2.0 は [deslop](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/cursor-team-kit/skills/deslop/SKILL.md)、[control-cli](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/cursor-team-kit/skills/control-cli/SKILL.md)、[control-ui](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/cursor-team-kit/skills/control-ui/SKILL.md) を持つ。前者はコード差分、後二者は対話端末またはブラウザ／Electron 等の操作 | 本体の `unslop` でコードの検査を代替できない。単体テストだけでは入力、ボタン、描画、スクリーンショットの効果を保証できない。`/create-skill` はホストの組込み |
| 手元の証拠を使う報告 | [ketchup](../upstream/pstack/skills/ketchup/SKILL.md#L13-L43) は既存素材から図や画像を示す。`/visualize` は選択肢の一つで本体に未同梱。[ketchup-video](../upstream/pstack/skills/ketchup-video/SKILL.md#L9-L29) はリポジトリ外に字幕焼込みの無音動画を生成 | 画面の録画で置き換えず、完成ファイルの各スライドを確認。新しい 3 語につき 1 秒以上の完全表示、遷移時間を除外。日本語の語分割は未定義なので読みやすさの実査も提案する |

### PR と作業領域

[Opening a PR](../upstream/pstack/skills/poteto-mode/playbooks/opening-a-pr.md)、[Babysit](../upstream/pstack/skills/poteto-mode/playbooks/babysit.md)、[Shipping](../upstream/pstack/skills/poteto-mode/playbooks/shipping.md) は別の状態を扱う。Git、worktree、ホストの PR ツール、GitHub CLI `gh`、または対象を解決できる Origin の `origin pr` が関係する。Origin CLI は Git のリモート名 `origin` と別。Graphite は必須ではない。通常の PR は ready で、見出しの順と短い説明を求める。本文は worker で 40 行以内、Opening では 40 行未満。両方がかかるときは 39 行以内なら両方を満たす。Benny には draft 限定の別規定がある。

[Bugbot の指摘](../upstream/pstack/skills/poteto-mode/references/bugbot-triage.md) は現コードで検証する入力。根拠付きで退ける場合と修正する場合、課金・データ・認証・セキュリティ等で判断を戻す場合を分ける。チェック、スレッド対応、監視、リベース、枝の更新、統合には別々の許可が要る。キュー投入、CI 成功、PR 統合、想定したコードが統合先に存在することも別の観測点。[各手順の例外](03-playbooks.md)を参照。

## 実行属性のある 5 ファイル

| ファイル | 静的に確認した挙動・副作用 |
| --- | --- |
| [watch-pr](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/watch-pr) | Bun の入口。引数の解釈前に [bootstrap.ts](../upstream/pstack/skills/poteto-mode/scripts/bootstrap.ts) が [package.json](../upstream/pstack/skills/poteto-mode/scripts/package.json) と [bun.lock](../upstream/pstack/skills/poteto-mode/scripts/bun.lock) の SHA-256 によるキーと依存物を検査。不一致時は固定ロックでインストールし `node_modules` に書き込み、再起動し得る。ヘルプ目的でも導入リスクがある。パッケージは `@cursor-skill/poteto-mode-tools`、実行依存は `commander 14.0.0`、開発用は `bun-types` と `typescript` |
| [worktree-audit.sh](../upstream/pstack/skills/poteto-mode/scripts/worktree-audit.sh) | Bash、Git、`gh` または Origin、`jq`、`rg`、`awk`、`stat` 等。基準を指定しなければ `origin/HEAD`、main、master の順。ローカル参照の更新を試み、一時ファイルで本人の PR を最大 1,000 件扱い、会話履歴とディスクも読む。候補を出すスクリプト。削除指示は別の手順書 |
| [log.sh](../upstream/pstack/skills/show-me-your-work/scripts/log.sh) | Bash。親ディレクトリ作成、空なら [6 列の見出し](../upstream/pstack/skills/show-me-your-work/references/decision-log-template.tsv)、UTC と 5 セルを追記。タブ・改行・CR を空白にし、`=`、`+`、`-`、`@` で始まるセルに引用符を付ける。排他や秘密の除去まで保証しない |
| [statechart](../upstream/pstack/skills/statechart/scripts/statechart) | シェルでリンク先をたどり Node 22.18〜22.x または 23.6 以上、Bun 1.1.5 以上、Deno 2 以上の順で探す。Deno 分岐は読書き・プロセス起動・環境変数を広く許可する。見つからない場合は 127。Windows ネイティブは [Node で直接起動する説明](../upstream/pstack/skills/statechart/SKILL.md#L13) がある |
| [test/java.ts](../upstream/pstack/skills/statechart/scripts/test/java.ts) | Java 呼出しの記録や再生、テスト用のプロセス起動等を扱う Node スクリプト。通常利用の 5 番目の入口ではない。[パッケージ](../upstream/pstack/skills/statechart/scripts/package.json) `@cursor-skill/statechart` の `fast-check 4.5.3` は開発用 |

実行属性がない TypeScript、Lean、表示用のモジュールも間接実行され得る。ファイルの実行属性だけでは副作用の範囲を確定できない。

### 監視の誤判定を防ぐ点

[引数](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/cli.ts#L82-L150) は単体、接続したスタック、取得した順序を固定したキューの 3 種。既定は 60 秒間隔、全体 300 秒、期限なし、連続問い合わせ失敗 5 回。出力は JSON、反復時は NDJSON、表示用の選択もある。[GitHub 読取](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/github.ts) と [分類](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/policy.ts#L218-L250) を分離し、競合、レビュー、CI、その他の統合条件の順に見る。スタックでは項目の種類を優先し全体を調べる。

[終了値](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/policy.ts#L315-L341) は競合 2、未解決の議論 3、チェック失敗 4、[時間切れ 5](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/policy.ts#L400-L410)、統合条件 6、問い合わせ失敗 7。`--status-only` は状態表示だけで 0 を返せる。`--allow-draft` は draft による判定を変えるだけ。[個別の判定関数](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/policy.ts#L8-L32) は `BLOCKED` でも先端の集計が `ERROR` または `FAILURE` でなければ `allowed` を返し得る。他の判定、ブランチ保護、承認、統合先を改めて確認する。終了値や分類単独から統合許可を導かない。

### 整理作業の危険箇所

[監査スクリプト](../upstream/pstack/skills/poteto-mode/scripts/worktree-audit.sh#L80-L128) は空白区切りの第 2 フィールドでパスを抽出し、未追跡を `scratch` と分け、通常の `status --porcelain` に含まれない無視ファイルを把握しない。リモート状態を表示するが分類の必須条件にはしていない。最近の履歴が見えない、PR が本人の一覧にない、基準更新に失敗した場合も判定を誤り得る。[整理手順](../upstream/pstack/skills/poteto-mode/playbooks/worktree-cleanup.md#L3-L10) 自身が「固定中・作業中の会話を優先」と注意する一方、未追跡を捨てられる扱いにし、強制削除、残留ファイル、シミュレーター、Xcode や Cursor の状態にまで範囲が及び得る。移植方針は一覧を返して止める。**一覧の safe 表示に削除許可を結び付けない。** T17 は実データを消さない試験とする。

### statechart と検証環境

- [TLA+ 実行部](../upstream/pstack/skills/statechart/scripts/run.ts#L187-L204) は `TLA2TOOLS` があればその JAR と `JAVA` または `java` を使う（説明では Java 11 以上）。なければ `mise` を調べ、不足時は [SHA-256 指定の tla2tools 1.7.4 と java@temurin-25](../upstream/pstack/skills/statechart/scripts/run.ts#L67-L69) を導入し得る。外から与えたツールの同一性は別途必要。TLC は有限に抑える。最初から無限状態を安全に打ち切る保証はない。
- [TLA+ の判定と図](../upstream/pstack/skills/statechart/SKILL.md#L80-L87) は区別する。500 状態超では反例経路だけで、不具合がなければ `chart.mmd` ができない場合がある。違反規則を外した後の再走は 10 万状態で打ち切る。未確認規則、縮約、制約外の状態、デッドロック検査の範囲も併記。図がないことを失敗、印がないことを合格と決めない。
- [Lean 4 の解決順](../upstream/pstack/skills/statechart/scripts/lean/run.ts#L178-L240) は `LEAN_SYSROOT`、PATH、`mise`。[固定版 v4.34.1 の自動取得表](../upstream/pstack/skills/statechart/scripts/lean/toolchain.ts#L1-L71) は macOS と Linux の x86_64／aarch64 に限定。Windows による手元の版の利用可否は別の検証。Lake 対象の [setup-file](../upstream/pstack/skills/statechart/scripts/lean/run.ts#L312-L335) は `.lake/` や `lake-manifest.json` を作り得る。パッケージのコード評価を伴うので、信頼確認と隔離が必要。
- [Lean の出力](../upstream/pstack/skills/statechart/SKILL.md#L89-L121) は補題図 60 ノード、証明木 40 ブロックまで。`sorry`、未完了、ネイティブ計算、追加公理は別扱い。`0` は許容した公理内で閉じた証明、`1` は監査の指摘、`2` は対象・入力・ツール等の異常、`130/143` は停止。図は別ビルドや独立の公理検査を置換しない。
- [表示モジュール](../upstream/pstack/skills/statechart/scripts/worker.ts#L22-L41) は `--view` を動的に import する。信用していない入力を単なるラベルとして渡せない。[出力処理](../upstream/pstack/skills/statechart/scripts/statechart.ts#L124-L225) は新規または空の場所に限定し、作業用ディレクトリを経由して 0 と 1 のときに結果を渡す。[SVG 化](../upstream/pstack/skills/statechart/references/render.md) には別途 `pele@1.9.0` の記載。ネットワーク、保存領域、プロセス管理、ツールの配布条件は実行前に個別確認する。

## 別々の自動化経路

### Benny

[同梱パック](../upstream/pstack/automations/benny/README.md) は 12 ファイル。稼働中のサービスや認証情報を含まない。[setup-benny](../upstream/pstack/automations/benny/skills/setup-benny/SKILL.md#L35-L64) は将来の設置先 `.cursor/automations/benny/` と共有スキルの登録先 `.cursor/settings.json` を分ける。後者は JSONC の既存設定を保ち `plugins.pstack.enabled` だけを合わせる意図。新規プロジェクト会話で `why`、`tdd`、`unslop` と 6 原則の解決を確認する。設定や経路表、機能表はコピー先の外、秘密はリポジトリ外。例示の [設定](../upstream/pstack/automations/benny/templates/configuration.example.yaml) は実データにしない。

1. [設置の流れ](../upstream/pstack/automations/benny/skills/setup-benny/SKILL.md#L170-L262) は新規の 2 件を組込み `automate` に順次渡してエディターで確認する。既存分は本人がエディターで更新する想定。重複作成、裏口からの登録、スレッド安全試験前の有効化は想定外。
2. [一次分類](../upstream/pstack/automations/benny/skills/triage-issue-reports/SKILL.md#L169-L232) は対象 Slack の新規親投稿を受け、添付・既知事例・担当と重複を確認。明白な新規事例だけ起票候補にする。同じ親スレッドへ判定を 1 回だけ返し再読。失敗してもチャンネル直下には再送しない。起票後に返信できない場合の取消等は削除も含み得るので、許可と結果確認を別に扱う。
3. [再現担当](../upstream/pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md#L9-L78) は同じ報告または設定時に決めた対応トリガーから開始。元チャンネルと親スレッド、設定した一次分類者、`[benny:bug]` または `[benny:performance]` を確認する。`[benny:other]`、偽装、矛盾、時間切れでは進まない。判定担当の返信だけを起動契機と決めつけない。
4. 既存担当や修正があれば [既存修正を検証](../upstream/pstack/automations/benny/skills/reproduce-and-fix-issues/references/verify-existing-fix.md)。[操作アダプター](../upstream/pstack/automations/benny/skills/reproduce-and-fix-issues/references/control-adapter.md) による再現、異議受付、予算、変更範囲、修正前後の証拠がそろった場合のみ [draft PR](../upstream/pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md#L214-L310)。統合・配備は行わず、後始末と保存期間を管理。
5. [子への制約](../upstream/pstack/automations/benny/FOR_AGENTS.md#L26-L34) は Slack 資格情報と送信能力を両方渡さないこと。元チャンネルの親投稿は禁止。別に設定した [運用チャンネルの状態投稿 1 件](../upstream/pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md#L107-L122) だけが例外。子に同じ認証や書込能力が残るなら委任を止める。

### make-bot-ui

[make-bot-ui](../upstream/pstack/skills/make-bot-ui/SKILL.md#L11-L73) は Grok Bot の `update_state` による webhook routine、専用の `secret-request`、ブラウザからの要求を受けるローカルサーバー、外向き POST を前提とする。`https://api2.cursor.sh/automations/webhook/<id>` と送信用キーは別。鍵はサーバー側だけで扱い、Authorization と `X-Automation-Key` を使う。8 秒、1 試行、失敗分はローカル記録からの回収に言及。再送や二重反映を避けるには実行結果の突合が要る。

[ネットワークと起床](../upstream/pstack/skills/make-bot-ui/SKILL.md#L55-L113) は全インターフェースへのバインド、Tailscale、疎通確認、外部入力の JSON 解釈を伴う。対象外のインターフェースでも待受け得る。HTTP 200 と意図した処理の完了を区別し、送信側鍵・POST 本文・ログの保護、到達範囲、認証、重複防止を別に審査する。鍵の受渡しやネットワーク公開を省略してボタンだけ用意しても同等とは扱わない。今回はいずれの経路も起動していない。
