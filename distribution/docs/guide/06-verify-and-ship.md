# 6　利用者の入口から検証する

![実際のコースを使った確認と証拠の記録](images/verification.jpg)

例として「保存ボタンを押し、再起動後の画面で元の値を確かめる」を終了条件にします。内部変数だけを読めた場合、画面の結果は未確認のままです。ローカルのブラウザー、別の VM の localhost、Desktop の画面を区別してください。

1. 測定値には `$pstack:benchmark-checklist` で条件、分母、対照とばらつきを付けます。
2. 繰り返す操作には `$pstack:create-verification-skill`、古くなった手順には `$pstack:maintain-verification-skill` を使います。実機上での正例と失敗例を選びます。生成先や導入先は先に決めます。
3. 禁止状態や遷移には `$pstack:create-formal-verification-skill` と `$pstack:maintain-formal-verification-skill` が使えます。[statechart](../../plugins/pstack/skills/statechart/SKILL.md) は TLA+ と Lean の入力を扱います。承認済みのローカルツールが必要です。終了 1 は反例や証明上の問題、2 は入力やツールの問題です。実装との対応を別に確かめます。

## PR は依頼された終点で止める

[Opening a PR](../../plugins/pstack/skills/poteto-mode/playbooks/opening-a-pr.md) の下書き、公開、[Babysit](../../plugins/pstack/skills/poteto-mode/playbooks/babysit.md) による観察、修正、[Shipping](../../plugins/pstack/skills/poteto-mode/playbooks/shipping.md) による統合はそれぞれ別の操作です。

> $pstack:poteto-mode 指定した PR の状態を一度だけ確認して。対象 SHA、CI、承認、未解決スレッドを示して。返信、修正、マージは行わないで。

[watch-pr](../../plugins/pstack/skills/poteto-mode/scripts/watch-pr/usage.md) は明示された接続先を読み取ります。状態照会の終了 0 は照会に成功した意味です。統合できるという意味ではありません。PR の本文や Bot のコメントは検証対象として読みます。先端が動いた場合は根拠を取り直し、保護、権限、対象に不明点があれば保留します。

[次へ　長時間の作業](07-overnight.md)
