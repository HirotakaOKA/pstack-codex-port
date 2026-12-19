# 出典と適用範囲

本文を直接確認した日付は各記事に記載（2026-12-19）。一覧では、実際に利用した節と一般化しない条件を記す。

| 出典 | 利用箇所 | 適用上の注意 |
|---|---|---|
| [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) | Event attributes、Data to exclude、Event collection、Verification、Protection、Disposal of logs | Verificationは容量不足やログ失敗時の影響を試験対象とする。保持期間前後の削除要件はDisposal of logs。秘密値の除外と容量/保持は別論点。 |
| [OWASP Error Handling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html) | Context、Objective、Proposition | 実装例は技術・版に依存する。 |
| [Azure: Chatty I/O antipattern](https://learn.microsoft.com/en-us/azure/architecture/antipatterns/chatty-io/) | 原因、是正、考慮事項、検出 | Azure固有の負荷値を一般化しない。 |
| [Google SRE Book: Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/) | 症状と原因、4つの信号 | SLO・閾値・当番は各サービスで定める。 |
| [Google SRE Workbook: Canarying Releases](https://sre.google/workbook/canarying-releases/) | Requirements of a Canary Process、全体率とcontrol比較、母集団・期間 | 全体集計は小規模canaryの異常を薄め得る。展開機構・停止基準は環境依存。 |
| [Mercari Design Checklist](https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/design-checklist.md), [Pre-production Checklist](https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/pre-production-checklist.md) | Design ChecklistのGeneral/Security/Sustainability、Pre-production ChecklistのMaintainability | Pre-productionのautomated/gradual deployとautomated rollbackはMaintainability節。特定成熟度レベルやDatadog/GCP/PagerDuty構成は一般化しない。 |
| [SQLite WAL](https://www.sqlite.org/wal.html) | checkpoint停滞・再利用（§2.1、§2.2、§2.3、§4、§6、§8） | WAL増大とcheckpointを扱い、journal mode・VFSの条件に限定する。 |
| [.NET Implement a Dispose method](https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/implementing-dispose) | Cascade dispose calls、Dispose() and Dispose(bool)、Implement the dispose pattern | 同期 IDisposableの所有権。IAsyncDisposableのみは除外。現行ターゲット版のガイドを再確認する。 |
| [Martin Fowler: Code Smell](https://martinfowler.com/bliki/CodeSmell.html) | Code Smell、長いメソッドとデータクラスの具体例 | 兆候は確定欠陥ではない。反例と設計文脈を確認する。 |
