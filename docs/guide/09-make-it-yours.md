# 9　手順を育てる

|やりたいこと|選ぶスキルと境界|
|---|---|
|自分が繰り返す作業を抽出する|`$pstack:automate-me`。本人が許可した記録だけを使い、提案と保存を分ける|
|この会話から教訓を残す|`$pstack:reflect`。変更候補と具体的な差分を先に確認する|
|同じ誤りを繰り返さない|`$pstack:correct`。再発を防ぐ仕組みと、その確認方法を一対にする|
|指示を減らす|`$pstack:no-prose`。外した場合と残した場合を同じ条件で盲検比較する|
|文章を整える|`$pstack:technical-writing` と `$pstack:unslop`。数値、引用、識別子、命令の範囲を保つ|
|Bot の操作案を考える|`$pstack:make-bot-ui`。サービス固有の要件を確認し、未接続なら案だけを渡す|

新しい作業を [Authoring a skill](../../plugins/pstack/skills/poteto-mode/playbooks/authoring-a-skill.md) でまとめるときは、元のプラグインに上書きせず、自分用の保存先、適用例、対象外の例、終了点を決めます。比較には [Eval](../../plugins/pstack/skills/poteto-mode/playbooks/eval.md) を使い、順序を逆にした組でも評価します。欠けた結果や条件の混入があれば保留してください。

[Benny](../../automations/benny/README.md) は別の手順集です。一次判定から再現へ進む条件や重複防止を確認し、下書きで止めます。実送信やイベント受信の設定は含みません。

[次へ　文例と注意点](10-recipes-and-pitfalls.md)
