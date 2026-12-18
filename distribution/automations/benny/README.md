# Benny

pstack の通常のスキル一覧には登録しません。このフォルダーを開き、[準備](skills/setup-benny/SKILL.md)、[一次判定](skills/triage-issue-reports/SKILL.md)、[再現と修正](skills/reproduce-and-fix-issues/SKILL.md) の順で必要な手順を明示的に選びます。[手動での入口](FOR_AGENTS.md) と [設定見本](templates/configuration.example.yaml) を使えます。

同梱の経路は手動かつ初期状態では下書き専用です。サービス登録、定期実行、投稿、起票、ドラフト PR 作成は行いません。元のワークフローを実サービスで動かすには、利用先の契約、発信者確認と各操作の承認、子の権限分離、重複排除と補償操作が別途必要です。指示文だけでこれらの条件を満たしたことにはなりません。

`node guard.mjs` に [合成イベント](example.json) と同じ形式の JSON を標準入力で渡すと、次に許される下書きの種類と停止理由を確認できます。入力値は説明用の判定材料です。結果は権限証明にも実際の送信にもなりません。終了 0 は下書き候補、1 は保留、2 は読取・入力エラーです。
