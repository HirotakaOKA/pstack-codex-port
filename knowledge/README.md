# エンジニアリング知見

公開一次資料をもとに、実装レビューや検証で再利用できる一般的な知見を記録する。事実と推奨を分け、適用条件・例外を含める。プロジェクト固有の仕様、ADR、運用手順がある場合はそちらを正本とし、本資料で置き換えない。

## 分野

- `observability/`: [機密値をログへ記録しない](observability/sensitive-logging.md)、[ログの保持と容量](observability/log-retention.md)、[利用者症状に結び付けた監視](observability/golden-signals.md)
- `operations/`: [内部エラーと利用者向け応答](operations/safe-error-responses.md)
- `performance/`: [依存先I/O往復](performance/chatty-io.md)
- `reliability/`: [カナリアリリース](reliability/canary-release.md)
- `data/`: [SQLite WALのcheckpoint停滞](data/sqlite-wal-checkpoint.md)
- `dotnet/`: [.NET IDisposableの所有権](dotnet/dispose-owned-resources.md)
- `code-quality/`: [Code Smellを調査の手掛かりとして扱う](code-quality/code-smells-as-review-signals.md)

各記事の適用範囲と `status` を読んでから利用する。出典の範囲と未一般化事項は [SOURCES.md](SOURCES.md) を参照。
