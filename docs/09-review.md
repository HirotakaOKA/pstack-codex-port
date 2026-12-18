# 敵対的レビューと修正記録

[概要](../README.md) ・ [判定の根拠](05-matrix.md) ・ [利用者の報告](07-evidence.md) ・ [試験案](08-tests.md) ・ [一次資料](10-sources.md)

**2026-12-18 UTC**。最初の調査案が誤っていると仮定し、配布担当、既存利用者、権限の審査者、運用担当、評価者の観点を順に切り替えて反証した。静的な再点検と資料同士の照合による自己レビューである。別のモデルによる独立監査、上流の `interrogate` の実行、実機での再現試験は行っていない。

## 配布担当と利用者の視点

| 指摘・対立仮説 | 再確認した証拠 | 調査資料で直したこと | 残る不確実性 |
| --- | --- | --- | --- |
| 同名の Codex 移植版や Claude Code 用の生成版を本家としていないか | [追加時の README](https://github.com/cursor/plugins/blob/24bd6eb895d63a6e76fabfea2cb344384d177d79/pstack/README.md)、[Cursor 掲載](https://cursor.com/marketplace/cursor/pstack)、両マニフェスト、MIT 名義、[生成版の説明](../upstream/pstack/README.md#L21-L32) | 正本を固定した `cursor/plugins/pstack` に限定。Claude 側の探索が先になる経路と、選ばれた後の共通マニフェストの優先を A1・A2 で分離 | 実際の配布クライアントや組織設定で何が導入されるかは T02・T20 |
| 60 件と数えて隠れた機能を落としていないか | 全 `SKILL.md` と親フォルダー名、[Benny の明示規定](../upstream/pstack/automations/benny/skills/setup-benny/SKILL.md#L48-L64)、[プレイブック一覧](../upstream/pstack/skills/poteto-mode/SKILL.md#L106-L110) | 36 作業＋24 原則、別枠の 3 件、子 2 役、内部 22 手順、外部プラグインと 5 実行属性ファイルを別々に記録 | ホストの候補数は契約・版・上限による。T02・T22 |
| 本家と同名なら衝突のため改名が必要ではないか | [#1504](https://github.com/cursor/plugins/issues/1504) と [CLI の名前解決](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/selection.rs#L149-L198) | ファイル名、`name`、ホストの修飾名、選択パスを分離。本家名の維持を明記し既存移植版の改名を採用しなかった | 同じ表示で異なる実体を区別できるかは画面ごとに T02 |
| `SKILL.md` を置けば発火条件も一致するか | [前書きの解析](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/parser.rs#L4-L27)、[ポリシーの既定](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/skills/src/model.rs#L22-L28)、[#734 の旧版測定](https://github.com/cursor/plugins/issues/734#issuecomment-6315706351) | A6 と A7 を分離。元キーだけでは抑止できない箇所、他の制御で明示性を保てる箇所、全無効化との違いを追記 | TypeScript の `paths` と抑止の組合せ、端末以外の適用範囲は T03・T04 |
| すべてを明示起動にすれば期待に合うか | [#300](https://github.com/cursor/plugins/pull/300)、[setup 専用化の提案](https://github.com/cursor/plugins/issues/1306)、[選択的な自動化の提案](https://github.com/cursor/plugins/issues/1318) | 59 件の抑止と setup の例外を基準にした。設定の保存許可を起動条件と分け、両方の異なる要望を任意案に限定 | 望む自動化の幅は利用者次第。暗黙の選択の有無だけで設定変更を許可しない |

## 環境差と権限の視点

| 指摘・対立仮説 | 再確認した証拠 | 調査資料で直したこと | 残る不確実性 |
| --- | --- | --- | --- |
| 「Cloud はプラグインも実画面も使えない」と言い切れるか | [Cloud のプラグイン確認](https://learn.chatgpt.com/docs/plugins)、[Browser](https://learn.chatgpt.com/docs/browser)、[現行](https://learn.chatgpt.com/docs/environments/cloud-environments) と [Legacy](https://learn.chatgpt.com/docs/environments/cloud-environment) | A3・C7・C8 で同じ端末への直接アクセスとクラウド側の操作を分離。CLI も端末専用パッケージ全般は部分対応と修正。旧版の通信・秘密の条件を一般化しなかった | 当該環境での掲載、許可、操作できるアプリは T09・T19 |
| 子を起動できれば本家の子役も読取専用も再現できるか | [役の探索](https://github.com/openai/codex/blob/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs/agent-roles/src/discovery.rs#L21-L35)、[Codex の継承](https://learn.chatgpt.com/docs/agent-configuration/subagents)、[comment-sicko](../upstream/pstack/agents/comment-sicko.md)、[no-comments](../upstream/pstack/skills/no-comments/SKILL.md#L13-L20) | B3〜B7 を分離。読取専用という README、編集を想定する本文、権限の強制を別にした。単独代行は独立検証の代わりに数えない | 正確な読取境界と承認継承は T07。コメント編集の許容範囲は本家の記述も一意でない |
| 異なるモデル名を選べば独立評価になるか | [Arena](../upstream/pstack/skills/arena/SKILL.md#L17-L28)、[役割ごとの設定](../upstream/pstack/skills/setup-pstack/SKILL.md#L20-L48)、[モデル指定の例外](../upstream/pstack/skills/poteto-mode/SKILL.md#L88-L98)、[#1351](https://github.com/cursor/plugins/issues/1351) | モデル、系列、ベンダー、provider を分離。固定識別子、旧既定と予算出力の重なり、実行中の枠切れも試験に追加。B8 は全環境で未確認 | 使えるモデル、費用と実際の送信先は契約に依存。T06・T08 |
| 「自律実行」の文言で外部を操作してよいか | [本体](../upstream/pstack/skills/poteto-mode/SKILL.md#L74-L82)、[原則](../upstream/pstack/skills/principle-never-block-on-the-human/SKILL.md)、[子の制約](../upstream/pstack/skills/poteto-mode/worker.md#L3-L11)、[Bugbot の判断](../upstream/pstack/skills/poteto-mode/references/bugbot-triage.md#L7-L13) | 外部送信と内部作業を分け、子が本人に質問できない場合は親へ戻す。本人の依頼、ホスト、接続先の権限の共通範囲を採用 | 組織や実行先のポリシーごとの許可は T09 |
| コミット前に検査すると書いてあれば Hook が必要か | 全パス、[本体の契機](../upstream/pstack/skills/poteto-mode/SKILL.md#L17-L29)、[配布資料](https://developers.openai.com/plugins/build/plugins) と [Hook の実行資料](https://learn.chatgpt.com/docs/hooks) の記述差 | 本家の実働 Hook 登録はゼロ。B13 は任意拡張と明記。プラグイン同梱とローカル Hook の扱いを分けた | CLI の全配布経路や Cloud の細部は未確認。T20 |
| Slack のイベントがあれば Benny、HTTP があれば Bot といえるか | [Scheduled の提供面とイベント](https://learn.chatgpt.com/docs/automations?surface=app)、[判定の補償](../upstream/pstack/automations/benny/skills/triage-issue-reports/SKILL.md#L202-L232)、[委任の条件](../upstream/pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md#L250-L265)、[Bot 受信条件](../upstream/pstack/skills/make-bot-ui/SKILL.md#L55-L73) | トリガー、本人性、スレッド固定、権限分離、二重処理、補償、鍵管理を分離。手動の判定文案と無人運用の差を明示 | 実際の分離や再配信時の保証は未確認。T18 は模擬先のみから始める |

## 運用と検証の視点

| 指摘・対立仮説 | 再確認した証拠 | 調査資料で直したこと | 残る不確実性 |
| --- | --- | --- | --- |
| 手順をたどれば必ず PR、監視、統合まで進むか | [調査](../upstream/pstack/skills/poteto-mode/playbooks/investigation.md)、[PR 作成](../upstream/pstack/skills/poteto-mode/playbooks/opening-a-pr.md)、[監視](../upstream/pstack/skills/poteto-mode/playbooks/babysit.md)、[Stack](../upstream/pstack/skills/poteto-mode/playbooks/autopilot-stack.md) | 個別の停止条件を記載。通常の ready と Benny の draft を区別。Stack は統合せず引渡し後も停止 | 権限、枝、承認、待機列の実状態は T15・T16 |
| 監視が緑なら対象も議論も安全か | [分類](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/policy.ts#L8-L32)、[PR の選択](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/github.ts#L674-L711)、[#1193](https://github.com/cursor/plugins/issues/1193)、[#1390](https://github.com/cursor/plugins/issues/1390) | 取得した子 PR と許可対象の差、通常コメント、保護、先端の再照合を追加。表示だけの終了値も分けた | 実際の権限差やページングの影響は T15。別のリポジトリを変更して調べていない |
| ログがあれば完全な再開と監査ができるか | [Hillclimb](../upstream/pstack/skills/poteto-mode/playbooks/hillclimb.md#L9)、[共通ログ](../upstream/pstack/skills/show-me-your-work/SKILL.md)、[停止](../upstream/pstack/skills/poteto-mode/playbooks/pause-safely.md)、[再開](../upstream/pstack/skills/poteto-mode/playbooks/session-pickup.md) | 列挙項目を数え直し、個別 9 項目と共通 6 列、別名のファイルを区別。再開メモ、原証跡、モデルの独立性を別に検査 | 記録の欠損、作業端末をまたぐ復元、同時追記は T12〜T14 |
| 監査結果が safe なら消せるか | [分類に使う項目](../upstream/pstack/skills/poteto-mode/scripts/worktree-audit.sh#L80-L128) と [削除手順](../upstream/pstack/skills/poteto-mode/playbooks/worktree-cleanup.md#L3-L10) | 未追跡、無視ファイル、空白のあるパス、未送信、固定会話を追加。削除を伴わない一覧が代替なので容量回収は未達とした | 実データを消す検査は対象外。T17 |
| ヘルプ表示やチャート生成なら外部実行はないか | [watch-pr の入口](../upstream/pstack/skills/poteto-mode/scripts/watch-pr/watch-pr)、[準備処理](../upstream/pstack/skills/poteto-mode/scripts/bootstrap.ts)、[TLC](../upstream/pstack/skills/statechart/scripts/run.ts#L187-L204)、[動的な表示コード](../upstream/pstack/skills/statechart/scripts/worker.ts#L22-L41) | オプション解析前の依存導入、動的 import、Lean パッケージ評価、ファイル出力を記載。実行属性の有無だけで範囲を決めない | 隔離した検証器と実行時の挙動は T11・T23 |
| 検査が通れば目的を満たしたか | [#1271](https://github.com/cursor/plugins/issues/1271)、[#1235](https://github.com/cursor/plugins/issues/1235)、[初回の検査範囲](../upstream/pstack/skills/create-verification-skill/SKILL.md#L36-L40) | 成功例に加え、故意の破損、対象動作の到達、検査の感度、対象画面での再現を観測点に追加 | 元報告の再現率、実プロジェクトの欠陥検出力は T10・T11・T19 |
| 好評、古い不具合、既存移植版の判断をそのまま採用していないか | [資料ごとの日付・発言主体](07-evidence.md)、[比較実験の制約](https://note.com/mochirepo/n/n9239cdce14eb)、[非空の出力先を拒否する現版](../upstream/pstack/skills/statechart/scripts/statechart.ts#L124-L136) | 非公式解説、本人の言葉、PR、要望、実測を分けた。撤回された報告は除外。好結果と同じ課題で差が出なかった例を併記 | 利用コミュニティ全体の代表性や移植後の品質は不明。T21 |

## 文書そのものを検査した結果

- 初稿で `docs/` から概要へのリンクを同じディレクトリに向けていた。共通の生成処理と該当箇所を修正し、`reflect` の行番号もファイル末尾までに直した。
- 試験を逆引きした際に実物検証 T10 が対応表からたどれなかった。C8・C15 からの参照を追加。対応表の 38 項目と 23 試験の関係は **61 組**。両方向の集合を突き合わせた。
- 本体 60、専用 3、子 2、手順 22 の各対象に、名前と実在パスが一致する表の行を一つずつ確認。原本中の単純な Markdown 相対リンクを抽出し、329 件の参照先を確認した。外部ページ、複雑な構文、本文内の自然言語による言及まで自動判定した結果ではない。
- 元の Git ツリーと展開後の SHA-256 を再計算し、[保全記録](../provenance/README.md) と照合した。原本 643 ファイル、ディレクトリ 145 件（原本の根を含む）、実行属性付き 5 件。原本と出典のツリーを比較対象に固定し、今回の追加物を Markdown に限った。

残る重要な問いは、指定したデータだけを扱えるか、手順を受け取った親と委任先が同じ版を読めるか、権限と独立性を実際に強制できるかの三つ。これらは [次のフェーズの試験](08-tests.md) で確かめる。今回の静的確認から実装済み、利用可能、無人運転可能とは判定しない。
