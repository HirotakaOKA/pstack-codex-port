# 7　長い作業を止め、再開する

![進行中の作業と判断記録を分けた夜間の作業台](images/overnight.jpg)

最初に短い手動の一周が完了することを確かめます。続けるときは達成条件、時間や費用の上限、作業場所、停止条件、許可する操作を決めます。

> $pstack:poteto-mode 手元の試験用コピーで表示のずれを直して。同じ条件の画像差分がゼロになるか、最大3回の比較まで。新しい依存物や外部接続が必要なら保留して、判断の記録と次に調べる場所を残して。

- 目標を追う 1 件は [Autonomous run](../../plugins/pstack/skills/poteto-mode/playbooks/autonomous-run.md)。複数の課題は [Autopilot-stack](../../plugins/pstack/skills/poteto-mode/playbooks/autopilot-stack.md) が引き渡しまで、[Autopilot-full](../../plugins/pstack/skills/poteto-mode/playbooks/autopilot-full.md) は別途許可済みの統合まで扱います。キューに入れただけで外部操作を許可したことにはなりません。
- [show-me-your-work](../../plugins/pstack/skills/show-me-your-work/SKILL.md) は判断ごとに時刻、段階、決定、理由、証拠、結果の6列を記録します。秘密、個人の履歴、不要な出力は記録しません。別々の担当には出力先を分けます。
- 「ここで一時停止。新しい書き込みはせず、現在地をこの会話に残して」で [Pause safely](../../plugins/pstack/skills/poteto-mode/playbooks/pause-safely.md) を使います。子と監視を止め、結果不明の操作も記します。
- 「前回の SHA と未完の操作を確認し、同じ終了条件で再開して」で [Session pickup](../../plugins/pstack/skills/poteto-mode/playbooks/session-pickup.md) を使います。変更済みの入力だけ再検査し、結果不明の操作は再送しません。

目標機能があっても、会話を閉じた後の常駐、タイマー、イベント受信、別 VM のファイル保持が保証されるわけではありません。提供されない場合は再開地点で止めます。自動化は別の選択です。

[次へ　24 の原則](08-principles.md)
