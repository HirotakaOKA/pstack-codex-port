# Linux 安定版での呼び出し確認

2026-12-18 UTC の追加検証。対象は [配布コミット 246b7554](https://github.com/HirotakaOKA/pstack-codex-port/commit/246b7554218a275e6c0cf0053188dc85872c5692) と、[作業コミット ab117195 の検査コード](https://github.com/HirotakaOKA/pstack-codex-port/blob/ab117195a88fef5530b68b00e5fc4ec447eac5b0/work/native_cli.py)。配布 tree は `ecfad48d64d0edac9a55a9591c996200c1680b34`。製品は変更していない。

## 利用者に関わる差

[公式の表示仕様](https://learn.chatgpt.com/docs/build-skills#skill-descriptions-in-codex-cli) と [暗黙の選択設定](https://learn.chatgpt.com/docs/build-skills#optional-metadata) を [既存の手順](invocation.md) で比較した。0.179.0 では初期一覧の説明が既定で省かれる。説明を戻す場合だけ `[features]` の `omit_skill_descriptions = false` を選べる。名前と場所は残り、名前を明示すれば60件とも本文が添付される。既存プロファイルを変更する必要はない。

|設定|初期候補|0.172.0-alpha.2 の説明|0.179.0 の説明|0.179.0 での明示指定|
|---|---|---|---|---|
|既定|setup-pstack|あり|なし|60件一致|
|`omit_skill_descriptions = true`|setup-pstack|なし|なし|60件一致|
|`omit_skill_descriptions = false`|setup-pstack|あり|あり|60件一致|
|false、使い捨てコピーで2件の policy を反転|teach|あり|あり|比較対象の teach と setup-pstack がともに一致|

- `codex-cli 0.179.0` のローカル marketplace へ `pstack@pstack-local` を登録し、版 `0.15.51-codex.1`、有効状態、60件の名前・説明・導入先とファイルを照合。解除後の一覧、キャッシュの撤去と認証ファイルが作られていないことも確認した。この試験ではプロセスからの IP ソケット作成を止めた。
- `--matrix` では自然文130件と明示60件を新規プロセスで個々に確認。自然文で初期候補となったのは setup-pstack だけ。入力へのスキル本文の直接添付は0件。明示時は60件とも対応するパスと本文が一致した。
- `--descriptions` は合計44回。3条件それぞれで、[20件の個別記録](tests/stable-call-evidence.tsv) に含む5例と、全60件を8組に分けた明示指定を検査。残る5例は policy の反転対照。以前との違いは版名と既定条件5例の説明欄だけだった。無関係な質問でも探索時に60件が読み取られた。OS の読取りだけでスキルを使ったとは判断できない。
- `--quotes` の [69件の記録](tests/stable-quote-evidence.tsv) は版名以外すべて前回と同一。60件の原名をそれぞれ `$pstack:原名` の形で引用した場合、60件とも本文が付いた。否定文、バッククォート、二重引用符、設定例でも付いた。同じ正式名を2回記すと添付は1件。`/poteto-mode`、`$teach`、実在しない修飾名、`pstack:teach` の4例では pstack 本文が付かなかった。名称の説明だけならドル記号を外す。
- `codex exec` の合計303回はループバックの固定応答を利用。試験モードごとに別の HOME と CODEX_HOME を作成し、空のプロジェクトで `--sandbox read-only`、`project_doc_max_bytes=0` を使用。固定応答試験では実モデルの推論や外部サービスへの書き込みを行っていない。実モデルの選択率、引用時の停止遵守、0.176.0 そのもの、別クライアントは未確認。今回の追試は登録・明示・抑制・説明・引用に限定した。

## 出所と再現

[OpenAI 公式の 0.179.0](https://github.com/openai/codex/releases/tag/rust-v0.179.0) は 2026-12-17 22:51:58 UTC 公開。検査時の最新安定版。Linux x86_64 向けの単体版で、[公式 API の配布情報](https://api.github.com/repos/openai/codex/releases/assets/898230708) にあるサイズと圧縮ファイルの SHA-256 を実行前に照合した。パッケージマネージャー、インストーラーは使用していない。

|対象|バイト数|SHA-256|
|---|---:|---|
|codex-x86_64-unknown-linux-musl.zst|93,389,196|`41ab5ebc88aabcbb53c854431142fbff32feb89a575f8a4a69699ed516a6fb6e`|
|展開した ELF 実測|313,966,136|`edfc602904a8b44824d8741ee1c38574ba880734157e17181de72aa56deac316`|
|利用した work/native_cli.py|35,988|`ebf194816a3e8c199eb5f5acbd1f9533ee074848d8045d415c3e9aa4face8e8e`|

再現する場合は、信頼した Linux の隔離環境で作業枝のルートを使用する。以下は同じファイルと試験を使う例。既存設定のある CLI ディレクトリを PATH に加えない。必要な Python 3.11 以降、Node 24、sh、dirname、libseccomp、curl、zstd、sha256sum があらかじめ利用できることを確認する。外部取得が許可されたときだけ実行する。検証後は一時領域の2ファイルを照合して削除し、既存 CLI の場所と配布 tree が変わらないことを確認した。

```sh
(
  set -eu
  umask 077
  box=$(mktemp -d)
  trap 'rm -f -- "$box/codex" "$box/release.zst" "$box/node" "$box/python3" && rmdir -- "$box"' EXIT
  curl -q --proto '=https' --proto-redir '=https' -fsSL \
    https://github.com/openai/codex/releases/download/rust-v0.179.0/codex-x86_64-unknown-linux-musl.zst \
    -o "$box/release.zst"
  test "$(wc -c < "$box/release.zst")" -eq 93389196
  printf '%s  %s\n' 41ab5ebc88aabcbb53c854431142fbff32feb89a575f8a4a69699ed516a6fb6e "$box/release.zst" | sha256sum --check
  zstd -dq "$box/release.zst" -o "$box/codex"
  printf '%s  %s\n' edfc602904a8b44824d8741ee1c38574ba880734157e17181de72aa56deac316 "$box/codex" | sha256sum --check
  chmod 500 "$box/codex"
  ln -s "$(command -v node)" "$box/node"
  ln -s "$(command -v python3)" "$box/python3"
  export PATH="$box:/usr/bin:/bin"
  test "$(command -v codex)" = "$box/codex"
  python3 -I -B - <<'PY'
import sys, tempfile
from pathlib import Path
sys.path.insert(0,'work')
from native_cli import Local, offline
offline()
with tempfile.TemporaryDirectory(prefix='stable',dir=Path.cwd().parent) as td:
    c=Local(td)
    assert c.cli=='codex-cli 0.179.0'
    c.install()
    c.skills()
    c.remove()
PY
  python3 -B work/native_cli.py --descriptions
  python3 -B work/native_cli.py --quotes
  python3 -B work/native_cli.py --matrix
)
```

## Windows の確認リスト

接続できる実機は Linux 1台。配布 SHA と追試直前の作業 SHA に対する GitHub Actions の push 実行は各0件。費用追加や新規連携のない既承認 Windows 環境は確認できず、環境を新設していない。既存の [検査手順](verification.md) と [比較プログラム](platform_checks.py) を利用できる。

1. ネイティブ Windows の OS、Git、Node、Python、Codex、PowerShell の版と CMD のコードページを記録する。WSL は別集計。
2. 作業枝で `python -B work/platform_checks.py` を実行する。空白と日本語のあるパス、8入口の標準出力・エラー・出力ファイル・終了コードを Node 直接実行と比較する。Node 不在時の127、実行ポリシーの拒否と引用の保持も個別に確認する。
3. 一時プロファイルで現在の配布 SHA を照合し、[導入手順](../distribution/README.md) に沿って登録元、版、各キャッシュ、有効状態、呼出し、解除を確認する。Linux 用の inotify と libseccomp の試験はそのまま Windows で実行せず、同じ入力に対して Windows で承認された固定応答と記録手段を用意できる場合だけ行う。
