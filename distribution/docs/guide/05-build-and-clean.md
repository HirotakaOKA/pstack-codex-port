# 5　小さく実装し、差分を確かめる

> $pstack:poteto-mode 読み込み失敗後も直前の設定を残して。診断は既に済んでいる。失敗を示すテスト、最小修正、実画面での確認まで。コミットや外部送信は不要。

|仕事|最初に渡す材料|
|---|---|
|[Bug fix](../../plugins/pstack/skills/poteto-mode/playbooks/bug-fix.md)|再現する入力、期待と実際、最後に動いた地点|
|[Feature](../../plugins/pstack/skills/poteto-mode/playbooks/feature.md)|利用者の入口、結果、触らない範囲|
|[Refactoring](../../plugins/pstack/skills/poteto-mode/playbooks/refactoring.md)|変えない挙動、それを観察する方法|
|[Perf issue](../../plugins/pstack/skills/poteto-mode/playbooks/perf-issue.md)|遅くなった操作、比較条件、測定のばらつき|

`$pstack:tdd` は一つの失敗を最初に示し、修正後に同じ入口で成功を確認します。TypeScript を対象とするときは `$pstack:typescript-best-practices` を明示的に選びます。拡張子だけで全作業に割り込む設定は加えません。

整理するときは自分の差分と既存の差分を区別します。`$pstack:no-comments` のレビューだけを依頼する場合は「削除候補だけ、編集なし」と添えます。ライセンス、公開契約、ツール必須の記述、外部仕様に由来する理由を残します。作業コピーの後片付けには [監査](../../plugins/pstack/skills/poteto-mode/scripts/worktree-audit.md) が使えます。保留の行や所有者不明の変更には触れません。

[次へ　検証と PR](06-verify-and-ship.md)
