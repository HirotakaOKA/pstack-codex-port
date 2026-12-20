# pstack for Codex

Lauren Tan の [pstack 0.15.51](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack) を Codex に移植した非公式版です。調査、設計、実装、レビューに使える60のスキルを収録しています。[MIT ライセンス](distribution/plugins/pstack/LICENSE)

## インストール方法

Git、Node.js（24系推奨）、`codex plugin` 対応の Codex CLI を使います。対象プロジェクトの外で実行し、`../対象プロジェクト` を既存プロジェクトのルートに置き換えてください。

```sh
git clone --single-branch --branch main https://github.com/HirotakaOKA/pstack-codex-port.git
cd pstack-codex-port
node distribution/pstack.mjs verify
node distribution/pstack.mjs copy-project "../対象プロジェクト"
node distribution/pstack.mjs verify --project "../対象プロジェクト"
```

コピー先は `.agents/plugins/marketplace.json` と `plugins/pstack/` だけです。既存ファイルは上書きしません。競合やエラーがあれば停止し、[取り込み手順](AGENTS.md) を確認してください。

**Codex で有効にする場合**は、対象プロジェクトのルートで `codex plugin marketplace list --json` を確認します。同じプロファイルの他のプロジェクトにも影響するため、別の同名登録があれば停止します。初回は次を実行します。

```sh
codex plugin marketplace add . --json
codex plugin add pstack@pstack-local --json
codex plugin list --marketplace pstack-local --json
```

`enabled` が `true`、`source.path` が対象の `plugins/pstack/` であることを確認します。`plugin add` が返した `installedPath` を使い、clone 側で `node distribution/pstack.mjs verify --cache "実際のinstalledPath"` を実行します。対象で新しい会話を開き、`$pstack:poteto-help` を選んでください。[登録・更新・解除の詳細](distribution/README.md)

## オプションのインストール

以下は `copy-project` で自動設定されません。必要なものだけを選び、同名のスキルや設定は上書きしないでください。

- **[manage-agent-memory](.agents/skills/manage-agent-memory/)** は開発知見を参照し、明示したときだけ記録する独立スキルです。この clone では配置済みです。別のプロジェクトには `.agents/skills/manage-agent-memory/` だけを同じ相対パスにコピーし、新しい会話で `$manage-agent-memory` を選びます。
- **[専用の子エージェント](distribution/plugins/pstack/roles/)** を使う場合は、対象の `plugins/pstack/roles/` から必要な `.toml` だけを `.codex/agents/` に同名でコピーします。
- **外部スキル**には、説明を短くする [caveman](https://github.com/JuliusBrussee/caveman/blob/main/INSTALL.md) と、既存コードの再利用を促す [ponytail](https://github.com/DietrichGebert/ponytail/blob/main/skills/ponytail/SKILL.md) があります。各リンク先で内容を確認し、対象プロジェクトに個別に導入してください。
