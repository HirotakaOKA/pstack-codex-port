# 4　設計を決める

![複数の設計と判断基準を並べる作業台](images/design.jpg)

> $pstack:architect 設定の保存先を切り替える設計を、型、関数の境界、失敗時に残す値で示して。まだ実装しないで。

- 同じ課題で複数案を比べるなら [arena](../../plugins/pstack/skills/arena/SKILL.md)。同じ入力、評価基準、費用上限を先に固定します。別の提供元による審査ができなければ、その事実を明記します。
- 異なる範囲を並行して調べるなら [swarm](../../plugins/pstack/skills/swarm/SKILL.md)。入力と出力先を分け、親が重複や抜けを確認します。最初の成功で終える競争と、全担当の確認が必要な分担を区別します。
- 設計の弱点や変更への反論は [interrogate](../../plugins/pstack/skills/interrogate/SKILL.md) に依頼します。周辺の利用者への影響は [blast-radius](../../plugins/pstack/skills/blast-radius/SKILL.md) で確認します。

迷いが小さな実験で解けるなら、隔離された場所で [Prototype](../../plugins/pstack/skills/poteto-mode/playbooks/prototype.md) を使います。共有ライブラリなら利用例と終了条件を README に先に書き、利用者に見える違いを比較します。設計が決まったら「依存順、担当ファイル、合格条件を含む計画まで」と依頼できます。

[次へ　実装と整理](05-build-and-clean.md)
