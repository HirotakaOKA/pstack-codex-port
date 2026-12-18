# 1　最初の一回を確かめる

[配布元の手順](../../README.md) で登録、導入、ファイル照合を済ませます。最初は書き込みのない依頼で動きを確かめてください。

> $pstack:poteto-help 既存の実装を理解したい。読む順番と、最初に投げる質問を一つ教えて。設定は変えないで。

プラグインが重複する場合は同じ名前を見て決めず、`pstack@pstack-local` と導入先の `skills/poteto-help/SKILL.md` を確認します。一覧にない場合は現在のプロファイル、マーケットプレイスのパス、導入版、有効状態、組織の制限を順に確認し、新しい会話を開きます。無効化したものを勝手に再登録しないでください。

## 自然文で見つからないとき

確実に指定するときは `$pstack:teach` のように名前で呼びます。`setup-pstack` 以外の59件には Codex の `allow_implicit_invocation: false` を指定しています。これらは自然文だけで自動選択されることを想定していません。明示したモードが必要な手順を開くことはあります。`setup-pstack` も候補に入るだけで、設定保存の同意は別です。

[Codex CLI の公式仕様](https://learn.chatgpt.com/docs/build-skills#skill-descriptions-in-codex-cli) では 0.176.0 から、モデルに最初に渡す一覧は原則として名前と場所だけです。説明も渡したい場合に限り、利用するプロファイルで `[features]` 内の `omit_skill_descriptions = false` を選んで Codex を再起動できます。他のスキルの説明にも影響します。pstack のために設定を変える必要はありません。この設定で59件の明示専用の扱いが解除されることもありません。

## 予算を選ぶ

> $pstack:setup-pstack 今の環境で選べるモデルだけで、予算 medium の9行を見せて。未確認の欄を明記し、保存は待って。

[配役表](../../plugins/pstack/skills/setup-pstack/models.md) の large、medium、small は推論量の希望です。利用料金の上限保証はありません。一人で進めるなら親から継承できます。独立の審査では同じ提供元を重ねても別の提供元にはなりません。確認できなければ席を空けます。モデル名と推論量の対応を確認した上で、必要なら信頼済みのプロジェクトの `.codex/pstack-models.json` か、指定したファイルに表だけを保存します。会話限りでも使えます。

通常の実操作テストと形式検証の準備はそれぞれ任意です。両方断っても、ほかの作業を始められます。

## 子エージェントは任意

まず [委任の条件](../../plugins/pstack/skills/poteto-mode/delegation.md) を読みます。利用可能なホストなら、必要に応じて [poteto-agent](../../plugins/pstack/roles/poteto-agent.toml) と [comment-sicko](../../plugins/pstack/roles/comment-sicko.toml) の中身を確認し、使いたい定義だけを同名でプロジェクトの `.codex/agents/` か自分専用の `$CODEX_HOME/agents/` に置けます。後者は通常ホーム配下の `.codex/agents/` です。同名ファイルがあれば上書きせず、どちらか一方に絞ってください。更新や解除時は自分で追加したファイルを個別に照合します。

新しい会話で役と説明を確認します。インストールだけでは登録されません。未登録なら許可済みの通常の子に同じ指示を渡すか、親が直列で進めて不足を記録します。初読の `worker.md` とスキルの絶対パスを実行先で確認します。読み取り専用という依頼だけではツール権限を制限できません。

[次へ　poteto-mode](02-poteto-mode.md)
