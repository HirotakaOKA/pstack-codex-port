# Benny

pstack の通常のスキル一覧には登録しません。このフォルダーを開き、[準備](skills/setup-benny/SKILL.md)、[一次判定](skills/triage-issue-reports/SKILL.md)、[再現と修正](skills/reproduce-and-fix-issues/SKILL.md) の順で必要な手順を明示的に選びます。[手動での入口](FOR_AGENTS.md) と [設定見本](templates/configuration.example.yaml) を使えます。

同梱の経路は手動かつ初期状態では下書き専用です。サービス登録、定期実行、投稿、起票、ドラフト PR 作成は行いません。元のワークフローを実サービスで動かすには、利用先の契約、発信者確認と各操作の承認、子の権限分離、重複排除と補償操作が別途必要です。指示文だけでこれらの条件を満たしたことにはなりません。

`node guard.mjs` に [合成イベント](example.json) と同じ形式の JSON を標準入力で渡すと、次に許される下書きの種類と停止理由を確認できます。入力値は説明用の判定材料です。結果は権限証明にも実際の送信にもなりません。終了 0 は下書き候補、1 は保留、2 は読取・入力エラーです。

## 判定に渡す値

[example.json](example.json) は架空の一次分類用です。`root` と `parent` は固定した元投稿の時刻、`topLevel` は対象がその親投稿という意味です。外部の本文から評価フラグを転記しないでください。`trackerAccepted` と `replyConfirmed` は **この段階の今回の操作** の既存結果です。不明や受理済みなら次を出さず、特に起票受付後の返信失敗は補償の要否を人に戻します。勝手な取消や再送はしません。入力間の記憶はなく、重複キーや履歴の照合は別途必要です。

再現側の入力は次の追加・変更を使います。`sender` と `trustedSender`、`verdictParent` と `root` は別々の証拠から確認します。`markers` は確認したマーカー名だけです。`existingFix` が真なら既存物の検証だけ、`reproduced` が偽なら結果報告だけを提案します。実画面での再現と修正の反復回数、根拠、異議受付期間、回帰の確認を省略できません。

```json
{
  "stage": "reproduce",
  "sender": "UCOORD",
  "trustedSender": "UCOORD",
  "verdictParent": "1000000000.000123",
  "verdictCount": 1,
  "markers": ["bug"],
  "assigned": false,
  "existingFix": false,
  "controlVerified": true,
  "reproduced": true,
  "baselineRuns": 2,
  "patchedRuns": 2,
  "evidenceVerified": true,
  "rootCauseVerified": true,
  "boundedFix": true,
  "fixVerified": true,
  "regressionChecks": true,
  "rejectionWindowClear": true,
  "draftAllowed": true
}
```

この判定は申告値を使った手動リハーサルです。ゼロから証明を作る機能、Slack で実際に受信する機能、永続的な重複排除、権限を付与する機能はありません。
