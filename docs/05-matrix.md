# Cursor と Codex の対応表

[概要](../README.md) ・ [本家の依存](04-runtime.md) ・ [手動・任意の選択肢](06-options.md) ・ [受け入れ試験](08-tests.md) ・ [出典](10-sources.md)

**共通の配布形式は有望だが、名前を解決した後の挙動に差がある。** 最初に確かめたいのは、明示したときだけの起動、参照する原本の版、委任先の制約、実物による検証である。下の表は 2026-12-18（UTC）に確認した文書・コード上の能力を示す。実機合格の表ではない。

## 判定の読み方

| 判定 | 使う条件 |
| --- | --- |
| 同等 | その行で限定した機能または形式を、同じ前提なら公式に使える。個別の pstack 実走確認は将来の試験 |
| 部分対応 | 目的の一部は満たせるが、手順・権限・自動性・対象範囲・結果のいずれかが変わる |
| 未対応 | 対象版の特定経路に直接の否定根拠がある。別方式で目的を達成できる可能性は残す |
| 未確認 | 一次資料だけで判定できない、資料が食い違う、または契約・版・アカウントで決まる。未対応と数えない |

- **CLI** はローカル Codex CLI。[公式変更履歴](https://learn.chatgpt.com/docs/changelog)の 2026-12-17 版 [rust-v0.179.0](https://github.com/openai/codex/releases/tag/rust-v0.179.0) に対応する [公開ソース](https://github.com/openai/codex/tree/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs) も読んだ。固定版以外への外挿はしない。
- **デスクトップ** は ChatGPT デスクトップアプリ内のローカル Codex と Worktree。アプリで Cloud を選んだら Cloud 列に移る。[環境の区分](https://learn.chatgpt.com/docs/environments/modes)。アプリ内の ChatGPT 画面、CLI、IDE 拡張のメニューは同一ではない。
- **Cloud** は現行 Codex Cloud タスク。[現行の環境](https://learn.chatgpt.com/docs/environments/cloud-environments)、[Legacy](https://learn.chatgpt.com/docs/environments/cloud-environment)、[Work Cloud のオーケストレーション](https://learn.chatgpt.com/docs/hooks)、[ChatGPT の Scheduled](https://learn.chatgpt.com/docs/automations?surface=app) を別に扱う。Cursor 側は固定版の意図に加えて、`cursor.com/docs` から転送された現行の [Agents Window 資料](https://docs.grok.com/build/agents-window/skills) も参照した。Terminal UI との違いは末尾に記す。

## 配布、名前と呼び出し

| ID と判定対象 | CLI | デスクトップ | Cloud | 根拠・残る差と試験 |
| --- | --- | --- | --- | --- |
| A1 共通 `plugin.json` と直下の `skills/` という構成 | 同等 | 同等 | 部分対応 | 本家 [共通定義](../upstream/pstack/plugin.json) が指定する [Agent Plugins 1.0.0](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json) と [OpenAI の配布仕様](https://developers.openai.com/plugins/build/plugins) が一致。[Cloud はそのアカウントで利用可能な対応プラグインに限定](https://learn.chatgpt.com/docs/plugins)。固定版の審査・導入は未検証。T01・T02 |
| A2 Cursor の `/add-plugin`、プロジェクト有効化、更新 | 部分対応 | 部分対応 | 部分対応 | ローカルは [マーケットプレイスと信頼済み設定](https://developers.openai.com/plugins/build/plugins)、CLI は `/plugins` など。Cloud では提供元とワークスペースの制御を再確認する。既存設定を流用できる証拠なし。T20 |
| A3 端末にだけ導入したパッケージ・ファイル・認証を直接使う | 部分対応 | 同等 | 未対応 | 同じローカルホストで使用を許された対象に限る。デスクトップ専用プラグインを CLI で使えるとは限らない。[Desktop only の制約](https://learn.chatgpt.com/docs/plugins) は Cloud 会話をアプリで開いても変わらない。別途許可した外部接続は別機能。T09 |
| A4 `SKILL.md` の名前・説明と必要時の本文読込 | 同等 | 同等 | 部分対応 | [スキルの仕様](https://learn.chatgpt.com/docs/build-skills)。単体スキル、対応プラグイン経由、ファイルを直接読む場合を区別。Cloud VM でこの配布物が自動発見されるかは未確認。T02 |
| A5 明示選択と同名候補の区別 | 部分対応 | 部分対応 | 未確認 | [CLI の /skills・$ と ChatGPT の @](https://learn.chatgpt.com/docs/build-skills)、[デスクトップの / 一覧・$](https://learn.chatgpt.com/docs/reference/slash-commands)。添付経路や修飾名を確認。Cloud で本体を選べる契約・候補名は不明。T02 |
| A6 Cursor の `disable-model-invocation` だけで自動起動を抑止 | 未対応 | 未確認 | 未確認 | CLI 固定版の [読取フィールド](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/parser.rs#L4-L27) と [別メタデータの読込](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/ext/skills/src/loader/host.rs#L346-L384)。本家のキーが抑止ポリシーに渡らない。T03 |
| A7 明示選択を残し、自動選択を抑止する能力 | 同等 | 同等 | 未確認 | [Codex の policy.allow_implicit_invocation](https://learn.chatgpt.com/docs/build-skills) は明示を許したまま抑止できる。ローカルの設定方式が異なる。配布・共有後にそれが保たれるかも調べる。T03 |
| A8 `paths` の glob、`icon`、`color` をそのまま解釈 | 未対応 | 未確認 | 未確認 | [Cursor 側のフィールド](https://docs.grok.com/build/agents-window/skills) と [CLI の前書き解析](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/parser.rs#L63-L91)。Codex の別の表示設定は条件付き適用を保証しない。T04 |
| A9 一度だけの添付と、明示終了まで続く Custom Mode | 部分対応 | 部分対応 | 未確認 | [本家側の継続操作](https://docs.grok.com/build/agents-window/skills)。Codex の明示言及・継続依頼・目標は利用できても、毎回の再添付と離脱挙動の一致は未確認。T04・T14 |
| A10 名前を変えず原則と兄弟ファイルをたどる | 部分対応 | 部分対応 | 部分対応 | ファイルが見える範囲では読める。ホスト別のルート・別 VM・リモートスキルの添付範囲、候補一覧の切詰めで差が出る。T02・T05・T07 |

### 名前の衝突と誤った配布元

1. CLI の [探索順](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/core-plugins/src/marketplace.rs#L22-L27) は `.agents/plugins/marketplace.json`、`.agents/plugins/api_marketplace.json`、`.claude-plugin/marketplace.json`、`.cursor-plugin/marketplace.json`。[最初に存在するものを選ぶ処理](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/core-plugins/src/marketplace.rs#L321-L331) がある。取得時の [上流ルート](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb) に `.agents/` はなく、[Claude 側](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/.claude-plugin/marketplace.json#L14-L15) の pstack は `./harness/pstack/claude-code`、[Cursor 側](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/.cursor-plugin/marketplace.json#L77-L78) は `pstack`。**上流のリポジトリ名だけから Cursor 原本の選択を保証できない。** これはこの探索経路からの推論で、導入結果の実測ではない。
2. 一覧から選ばれた後のパッケージ内では、CLI の [マニフェスト探索](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/utils/plugins/src/plugin_namespace.rs#L7-L58) が Agent Plugins のスキーマを宣言したルートの `plugin.json` を先に見る。同じ場所に Cursor 用の定義があっても二つを合成するとは読めない。共通形式の [読み手は直下のスキルを列挙](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/core-plugins/src/loader.rs#L1056-L1105) し、マニフェスト名を渡す。[名前の解決](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/ext/skills/src/loader/host.rs#L263-L316) と [名前空間の付与](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/ext/skills/src/loader/namespace.rs#L174-L185) により、この経路なら `poteto-mode` の有効名は `pstack:poteto-mode` と予測できる。[コロンを許す文字判定](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/mentions.rs#L224-L228) もある。本家 `name` やフォルダーを変更する必要はない。ホスト側で付く接頭辞、表示、実際の選択対象を別々に記録する。
3. [ローカルの探索範囲](https://learn.chatgpt.com/docs/build-skills) は作業ディレクトリからリポジトリの根までの `.agents/skills`、利用者の `~/.agents/skills`、管理者・システム等。同名は統合されず、両方が候補になる場合がある。CLI の [パス指定と裸の名前の判定](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/selection.rs#L149-L198) では、名前だけの指定は同名スキル数が 1 かつ同名コネクター数が 0 の場合に限られる。導入元と対象パスの確認で誤選択を検出する。本体の最長名は `principle-separate-before-serializing-shared-state` の 50 文字で、`pstack:` 付きでは 57 文字。長さだけで改名が必要とはいえない。
4. CLI 0.176.0 以降、初期一覧は既定で名前と場所。[一覧の上限](https://learn.chatgpt.com/docs/build-skills) は既定で文脈長の 2%、文脈長不明なら 8,000 文字。説明を含める場合も同じ枠で、先に説明が縮まり、なお超過なら項目の省略と警告がある。選択後の本文は別。画面の一覧、モデルが最初に見た一覧、実際に読んだ本文を同一視しない。
5. CLI の [ポリシー未指定時は自動選択を許す既定](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/model.rs#L22-L28) と [agents/openai.yaml の読込](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/metadata.rs#L26-L55) が重要。`[[skills.config]]` による無効化は明示呼び出しにも及ぶ。設定なしで原本を置いただけでは、59 件を自動選択から除く本家の意図は保てない。選択を抑止しても、他の技能が読めるファイルへのアクセス制限にはならない。

## 規則、委任、権限

| ID と判定対象 | CLI | デスクトップ | Cloud | 根拠・残る差と試験 |
| --- | --- | --- | --- | --- |
| B1 常時適用 MDC と役割規則 | 部分対応 | 部分対応 | 未確認 | [Cursor の .mdc](https://docs.grok.com/build/agents-window/rules) と [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)、[Codex の設定](https://learn.chatgpt.com/docs/config-file/config-basic) は探索単位と反映時点が異なる。個人設定がクラウドに渡る前提を置かない。T06・T20 |
| B2 対話による予算、個別モデル、任意の追加提案 | 部分対応 | 部分対応 | 未確認 | [CLI のモデル選択](https://learn.chatgpt.com/docs/codex/cli) と [役割ごとの指定](https://learn.chatgpt.com/docs/agent-configuration/subagents) はある。Cursor の `Task` が受理する識別子の列挙、`AskQuestion`、9 行の更新や費用対応は別。T06 |
| B3 別の会話に作業を任せて待ち、結果をまとめる | 同等 | 同等 | 部分対応 | [委任・待機・追加指示・終了](https://learn.chatgpt.com/docs/agent-configuration/subagents) はローカルで確認。ホスト型の委任と [個別 Cloud タスク](https://learn.chatgpt.com/docs/cloud) は利用条件が異なる。同じ親から別 VM を起動する保証は別行。T07 |
| B4 `agents/*.md` をそのままカスタム役として登録 | 未対応 | 未確認 | 未確認 | CLI の [プラグインの対象](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/plugin/src/manifest.rs#L17-L25)、[探索先](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/agent-roles/src/loader.rs#L75-L83)、[拡張子の条件](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/agent-roles/src/discovery.rs#L21-L35)。デスクトップにも TOML の案内があるが、他の入口まで否定しない。T07 |
| B5 名前・モデル・指示のある専用役の定義 | 部分対応 | 部分対応 | 未確認 | [独立した TOML の役割定義](https://learn.chatgpt.com/docs/agent-configuration/subagents)。本家の `is_background`・`readonly`・Task の設定をそのまま保持できるとはいえない。T07 |
| B6 子の役割ファイルだけで親と別の provider、権限、MCP 構成に替える | 未対応 | 未対応 | 未確認 | [親からの継承制約](https://learn.chatgpt.com/docs/agent-configuration/subagents)。機能の一部を落とす設定はある。provider と実際のモデルベンダーは別で、異ベンダー評価の可否は B8。T07・T09 |
| B7 書込可能な親のまま、子の指示文だけで読取専用を強制 | 未対応 | 未対応 | 未確認 | [指示は独立した読取専用サンドボックスを作らない](https://learn.chatgpt.com/docs/agent-configuration/subagents)。別の読取専用セッションや公開可能な入力だけの手動審査は部分代替。T07・T18 |
| B8 Arena の三つの既定モデルと別ベンダー判定を同じ構成で使う | 未確認 | 未確認 | 未確認 | 名寄せ、契約、選べるモデル、実際の提供元、データ送付許可の証拠が必要。[複数モデルの指定](https://learn.chatgpt.com/docs/agent-configuration/subagents)だけでは確定できない。同一ベンダーでの複数試行は部分対応。T06・T08 |
| B9 `Task` の一括起動、`environment`、`cloud_base_branch` と Project worker | 部分対応 | 部分対応 | 部分対応 | [複数担当](https://learn.chatgpt.com/docs/agent-configuration/subagents)、[別の作業ツリー](https://learn.chatgpt.com/docs/environments/git-worktrees)、[分離したクラウド作業領域](https://learn.chatgpt.com/docs/environments/cloud-environments) はある。単一呼び出しで同じ開始枝・同時性・追跡・停止を得られるかは未確認。T07・T08・T14 |
| B10 進捗一覧と `worker.md` の先頭指示 | 部分対応 | 部分対応 | 部分対応 | 手順と冒頭行は文書化できる。[Plan モード](https://learn.chatgpt.com/docs/reference/slash-commands) は元の ToDo の逐語転記、実行・停止、各担当の初読を保証しない。T05・T07 |
| B11 同一ホストでの STDIO と Streamable HTTP MCP 接続 | 同等 | 同等 | 部分対応 | [同じ Codex ホストでの設定共有](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)。[Cursor Cloud の HTTP・stdio](https://docs.grok.com/build/agents-window/cloud-agent) と異なり Codex Cloud は [使えるプラグインを個別確認](https://learn.chatgpt.com/docs/plugins)。ローカル設定の同期は前提にしない。T09 |
| B12 MCP・シェル・書込の都度承認と無人動作 | 部分対応 | 部分対応 | 部分対応 | [サンドボックスと承認](https://learn.chatgpt.com/docs/agent-approvals-security)、[非対話で追加承認が必要な場合の失敗](https://learn.chatgpt.com/docs/agent-configuration/subagents)、[Cloud の接続・ポリシー](https://learn.chatgpt.com/docs/environments/cloud-environments)。エージェントに指示しても接続先の認証・認可は得られない。T09・T14 |
| B13 任意のライフサイクル Hook による観察 | 部分対応 | 部分対応 | 未確認 | [Cursor フック](https://docs.grok.com/build/agents-window/hooks) と [Codex フック](https://learn.chatgpt.com/docs/hooks) でイベント、形式、信頼確認が異なる。本家に実働定義はない。任意の拡張の可能性だけを評価。T20 |

### 設定と権限で残る差

- [AGENTS.md の探索](https://learn.chatgpt.com/docs/agent-configuration/agents-md) は開始時にグローバル、プロジェクトの根から現在地の順。一階層につき `AGENTS.override.md`、`AGENTS.md`、設定した代替名の順で最初の対象を選び、既定で合計 32 KiB。全スキル本文を常時挿入すると、他の指示を押し出し、一回だけ使いたい人にも効く。[設定の優先順位](https://learn.chatgpt.com/docs/config-file/config-basic) は CLI 指定、信頼済みプロジェクトの近い設定、選択したプロファイル、ユーザー、クラウド管理の既定、システム、組込みの順。強制要件は既定値の順序とは別に働く。
- [ローカルの委任](https://learn.chatgpt.com/docs/agent-configuration/subagents) は明示依頼または適用されるプロジェクト指示・スキルの依頼が契機。`default`、`worker`、`explorer` を本家の役名と混同しない。`~/.codex/agents/` と `.codex/agents/` の各 TOML は `name`、`description`、`developer_instructions` が必要。指定したモデルと推論強度は役定義が優先し、明示要求、全体既定、親の設定も関係する。モデルのみ指定した場合の強度の決まり方にも例外がある。`agents.enabled`、`agents.max_concurrent_threads_per_session` と利用枠を事前確認し、固定の子数や無制限の入れ子を前提にしない。CLI は `/subagents` で確認できる。
- 役定義では一部のツールやスキルを無効化できる。これだけで Slack 資格情報の隔離や Git 操作禁止を証明できない。親ごと読取専用にしても外部 MCP の書込能力は個別に検査する。[MCP の資格情報と接続方式](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)、[端末でのファイルとネットワークの許可](https://learn.chatgpt.com/docs/agent-approvals-security)、API 側の対象リポジトリ・チャンネル権限を別々に記録する。
- [ローカルの Hook](https://learn.chatgpt.com/docs/hooks) はシステム、`$CODEX_HOME/hooks.json`、信頼済みプロジェクトの `.codex/hooks.json`、設定ファイル等から読み得る。非管理の定義は確認・信頼が必要。開始、子の開始・終了、入力、モデル要求、ツールの前後、承認要求、圧縮の前後、停止、割込み、セッション終了には別イベントがある。`Interrupt` と `SessionEnd` は子用ではない。複数のコマンド型 Hook が並行で動く場合もあり、一つが他の実行を必ず止める仕組みにはできない。
- [配布資料](https://developers.openai.com/plugins/build/plugins) は同梱 Hook を手動導入のデスクトップ向けとし、公開ディレクトリの対象外としている。一方 [実行資料](https://learn.chatgpt.com/docs/hooks) にはプラグイン Hook の CLI 確認方法もある。CLI の個別配布経路の対応は**未確認**。また同資料の Work Cloud の条件付き Global MCP Hook 制限は、全ての Codex Cloud VM に対する断定材料に使わない。原本の機能を保つために新しい Hook を必須化する理由はない。

## 作業環境、継続、周辺のサービス

| ID と判定対象 | CLI | デスクトップ | Cloud | 根拠・残る差と試験 |
| --- | --- | --- | --- | --- |
| C1 同一 Git リポジトリで作業コピーを分ける | 同等 | 同等 | 部分対応 | [CLI のローカル --worktree](https://learn.chatgpt.com/docs/developer-commands) と [デスクトップの Worktree](https://learn.chatgpt.com/docs/environments/git-worktrees)。Cloud はタスクごとに分離。ブランチ・保留変更・無視ファイルの受渡しは別に検査。T07・T17 |
| C2 同じ作業を続ける、再開する | 部分対応 | 部分対応 | 部分対応 | [CLI の resume と fork](https://learn.chatgpt.com/docs/developer-commands)、[アプリの fork と compact](https://learn.chatgpt.com/docs/reference/slash-commands)、[既存 Cloud タスクの再開](https://learn.chatgpt.com/docs/environments/cloud-environments)。一時ファイルや稼働中プロセスを復元できるとは限らない。T14 |
| C3 過去の会話を横断して全ツール履歴を照合する | 部分対応 | 部分対応 | 未確認 | [CLI の実行記録・JSONL](https://learn.chatgpt.com/docs/developer-commands) と会話の閲覧は素材になり得る。Cursor のプロジェクト単位の記録と同じ粒度、同意、検索範囲ではない。T12・T13・T21 |
| C4 目標の追跡、イベント待ち、時刻による再確認 | 部分対応 | 部分対応 | 部分対応 | [CLI の Goal と対応モデルの Persistent](https://learn.chatgpt.com/docs/long-running-work?surface=app)、[端末を閉じた後も進む Cloud](https://learn.chatgpt.com/docs/cloud)。`/loop` の二重の監視、再開時刻、親子停止、複数タスクの同期とは別。T14・T16 |
| C5 時刻指定の Scheduled 管理画面 | 未対応 | 同等 | 未確認 | [製品による提供範囲](https://learn.chatgpt.com/docs/automations?surface=app)。ローカルで時刻指定の設定・管理ができる範囲の評価。デスクトップは端末とアプリの稼働が条件。Web の Scheduled と Codex Cloud タスクの一体性は未確認。T14 |
| C6 Scheduled の Slack／GitHub イベント起動 | 未対応 | 未対応 | 未確認 | [対象プランの ChatGPT Web・モバイルで提供](https://learn.chatgpt.com/docs/automations?surface=app)。その画面での提供と Cloud 内の実行権限は別。対象外の手段による手動処理は残る。T18 |
| C7 利用者端末の localhost を同じ端末の組込みブラウザで操作する | 未対応 | 同等 | 未対応 | [CLI には組込み Browser がなく、Cloud の localhost は VM](https://learn.chatgpt.com/docs/browser)。デスクトップで利用可能な場合のみ。既存のテスト装置や許可済みの接続は目的の部分代替。T19 |
| C8 実際の対象を操作し、画面・CLI・映像の証拠を返す | 部分対応 | 部分対応 | 部分対応 | [Cloud の Browser Use](https://learn.chatgpt.com/docs/browser) と [対応端末の Computer Use](https://learn.chatgpt.com/docs/computer-use)、コマンド実行は候補。端末独自の IDE、TUI の入力、自動比較や動画の可読性には追加検証が要る。T10・T19・T23 |
| C9 同梱の Bash・Bun・Node・TLC・Lean 補助機能一式 | 未確認 | 未確認 | 未確認 | [ローカル実行](https://learn.chatgpt.com/docs/codex/cli) と [Cloud の開発環境](https://learn.chatgpt.com/docs/environments/cloud-environments) はコマンドを扱える。必要な版、外部取得、書込先、権限、隔離は別。[静的な依存調査](04-runtime.md)を参照。T11・T12・T23 |
| C10 PR 閲覧・レビュー・作成・監視・統合 | 部分対応 | 部分対応 | 部分対応 | [CLI の review](https://learn.chatgpt.com/docs/developer-commands)、[アプリの /review](https://learn.chatgpt.com/docs/reference/slash-commands)、[Cloud の差分確認と PR 作成](https://learn.chatgpt.com/docs/cloud) がある。既存の連携で CI、全議論、保護、キュー、積み直しまで一致する保証なし。T15・T16 |
| C11 Cursor Bugbot と指摘検証 | 部分対応 | 部分対応 | 部分対応 | [外部レビュー製品](https://docs.grok.com/build/agents-window/bugbot) がすでに生成した指摘を読める場合に検証可能。Codex のレビューとは発火条件、指摘、識別子が異なる。T15 |
| C12 固定中の会話、作業状態、不要物を判定して整理 | 部分対応 | 部分対応 | 未確認 | [手元の Git 作業コピー](https://learn.chatgpt.com/docs/environments/git-worktrees) と Cursor の履歴・固定状態は別。VM の寿命を理由に利用者データを消さない。T17 |
| C13 Benny の 2 段階、信頼判定、子の権限分離、補償処理 | 部分対応 | 部分対応 | 未確認 | [イベント条件](https://learn.chatgpt.com/docs/automations?surface=app)、[接続](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) と [子への権限継承](https://learn.chatgpt.com/docs/agent-configuration/subagents) に差。手元での手動判定・再現までなら可能。無人処理全体を裏付ける試験はない。T18 |
| C14 Grok Bot 専用の受信 URL・秘密入力カード・routine 操作 | 未確認 | 未確認 | 未確認 | [元の要求](../upstream/pstack/skills/make-bot-ui/SKILL.md#L13-L69) に対する一式の提供を確認できない。[列挙されたイベント](https://learn.chatgpt.com/docs/automations?surface=app) や [通信先限定の秘密](https://learn.chatgpt.com/docs/environments/cloud-environments) の存在から任意の webhook 受付を推定しない。T18 |
| C15 文章の校正、原則の適用、手順を選ぶ推論 | 部分対応 | 部分対応 | 部分対応 | [本文を読み作業手順に使う](https://learn.chatgpt.com/docs/build-skills)ことは可能。モデル差、文脈、言語、参照漏れ、品質を静的な形式一致で判定しない。T05・T10・T22 |

### 作業境界をまたぐとき

- **ローカルと作業ツリー**。[アプリで作った作業ツリー](https://learn.chatgpt.com/docs/environments/git-worktrees) は既定で detached HEAD。選択した作業中の枝の変更を持ち込む場合がある。`.worktreeinclude` の対象や無視された `AGENTS.override.md` の自動コピーに注意。CLI で手動作成した Git worktree やリモートに同じ挙動を当てはめない。複数の作業コピーは別のセキュリティ境界ではない。
- **現行 Cloud**。[環境の準備と再開](https://learn.chatgpt.com/docs/environments/cloud-environments) ではリポジトリ未選択で始められる場合があり、公開済みの環境は設定を再利用できる。依存関係等の Install script とサービス確認等の Start skill は別。新規タスクは準備したファイルから、既存タスクは保存済みの状態から続く。更新後は再発行・新規タスクで確認する。既存タスクに変更が自動反映されると見込まない。環境作成時にも依存導入が起こり得るため今回は作成していない。
- **通信と秘密**。同じ[環境設定資料](https://learn.chatgpt.com/docs/environments/cloud-environments)では、通常の環境変数と Network secret を区別している。後者は許可先への HTTPS 443 通信でプロキシが値を代入し、セットアップ中とタスク中に使える。保存により接続先が許可される場合もある。公開インターネット、VPN、サービス側の権限は別。[Legacy の環境](https://learn.chatgpt.com/docs/environments/cloud-environment)に記された準備時だけの秘密、既定のタスク通信制限、最大 12 時間のキャッシュを現行の全タスクに一般化しない。
- **起動と待機**。[Scheduled](https://learn.chatgpt.com/docs/automations?surface=app) は時刻とイベントを一つのタスクに混在できず、近接するイベントを一実行にまとめる場合がある。Slack の編集・削除・リアクション・DM は対象外。Web の定期処理は常設のローカル作業ツリーを持たない。Benny が要求する判定件数、発行元の信頼、二重起票防止をこれだけで満たせない。
- **Cursor の対象面**。現行 [プラグイン資料](https://docs.grok.com/build/agents-window/plugins) は共通形式と `.cursor-plugin/plugin.json` を区別する。[ルールの資料](https://docs.grok.com/build/agents-window/rules) でも Agents Window の `.mdc` と Terminal UI の `.md` が異なる。[子エージェント](https://docs.grok.com/build/agents-window/subagents) の場所や既定も違う。固定版 README の「CLI」を現行の別画面にもそのまま適用しない。基準試験では画面・版・実行場所を指定する。

## スキル表から対応表への引き方

全項目に A1〜A10 と C15 が関係する。さらに [各スキルの試験番号](02-skills.md) から [試験の ID と対応行](08-tests.md) を逆引きできる。例えば `how` は B3・B7、`arena` は B3〜B9 と C1、`recall` は B11・C3、`statechart` は C9、`make-bot-ui` は C14 が主な追加条件。組合せに未検証の条件が一つでもあれば、スキル全体を「同等」と宣言しない。
