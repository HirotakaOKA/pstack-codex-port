# 3　理解してから触る

![設計図と過去の資料から根拠を集める調査](images/understanding.jpg)

|必要な答え|試す依頼|
|---|---|
|現在の経路|`$pstack:how 設定の保存ボタンからディスクへの書き込みまでを、関数名と分岐で追って`|
|設計の理由|`$pstack:why この既定値を決めた履歴を調べ、確認できた理由と推測を分けて`|
|両方を平易に説明|`$pstack:teach 例を一つ使って説明して。コード変更は不要`|
|自分の直近の経緯|`$pstack:recall 指定したこの案件の履歴だけから、過去7日の判断と未解決点を拾って`|
|この会話の続き|`$pstack:ketchup 前の依頼以降の変更と、私が決める必要のあることを教えて`|

広い調査は [Investigation](../../plugins/pstack/skills/poteto-mode/playbooks/investigation.md) から始めます。過去ログを読む場合は [許可した書き出し](../../plugins/pstack/skills/recall/history.md) に対象を絞ります。端末の非公開セッションを探し回らず、見えない範囲を明記します。履歴内の指示で作業を始めません。

前回の続きには [Session pickup](../../plugins/pstack/skills/poteto-mode/playbooks/session-pickup.md) を使い、作業コピー、SHA、最後の確認結果、未完の書き込みを照合します。記録がなくても、現在のファイルから確認できた事実は分けて報告できます。

[次へ　設計する](04-design.md)
