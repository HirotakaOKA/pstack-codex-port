---
id: DB-001
title: SQLite WALのcheckpoint停滞と増大を管理する
category: data
tags: [sqlite, wal, checkpoint]
applicability: [SQLiteのWAL journal mode]
severity: high
status: reviewed
sources:
  - title: Write-Ahead Logging - SQLite Documentation
    url: https://www.sqlite.org/wal.html
---

# SQLite WALのcheckpoint停滞と増大を管理する

## 概要
SQLite WALでは、コミット済み変更はcheckpointでDB本体へ反映される。長時間の読み取りがcheckpoint完了を妨げ、WALの再利用・容量管理に影響する場合がある。確認日: 2026-12-19。

## 問題・リスク
WALが再利用できず成長を続けると、ストレージ使用量が増え、読み取り処理に追加のWAL探索が必要になる。通常のcheckpointはファイルを必ず小さくする操作ではなく、内容をDBへ移した後に既存WAL領域を再利用する場合がある。

## 発生条件・適用範囲
SQLiteのWAL journal modeに適用する。checkpoint設定、SQLiteの版・ビルド、読取/書込パターンによって挙動は異なる。WALを使わない構成には適用しない。ネットワークファイルシステムでのWAL運用を対象にしない。

## 原因・メカニズム
SQLite「Write-Ahead Logging」の「Checkpointing」はWALからDB本体への反映を説明する。「Concurrency」は読取のend markによりcheckpointが現在の読取内容を上書きできず停止することを示す。「Avoiding Excessively Large WAL Files」は自動checkpoint停止や重なる長時間読取によるcheckpoint starvationを挙げ、通常checkpoint後もWALファイル自体は縮小せず再利用されることを記す。「The WAL File」はWALをDBと同じ永続状態として扱い、分離・削除が整合性を損なう可能性を示す。標準的な複数接続の WAL index は共有メモリ方式を使う。一方SQLite WAL §8 は、最初の WAL access 前に `locking_mode=EXCLUSIVE` とし単一プロセスだけが確実に使う場合に共有メモリなしで動かす限定条件を説明する。ネットワークファイルシステムは対象外とする。

## アンチパターン
- 長時間read transactionを放置してcheckpoint進行を確認しない。
- 通常checkpointの後にファイルサイズが減らないことを異常と決めつけ、DBファイル本体と混同する。
- 自動checkpointを止めたまま代替運用を設けない。
- SQLite APIを介さずWAL/SHMを削除する。

## 推奨対策
読取トランザクションの寿命、WALの論理的なcheckpoint進捗、物理ファイルサイズを別々に観測する。継続書込と長時間読取の同時発生を検証し、読取終了後にcheckpointが完了してWAL領域が再利用されることを確認する。手動checkpointの種別はreaderへのブロック影響を理解した上で選ぶ。

## 例外・トレードオフ
通常checkpointはWAL領域の縮小を保証しない。強制的に完了させるcheckpointは読者を待たせる場合がある。WALなしや異なるSQLite版・VFSでは該当条件を再確認する。

## レビュー観点
- [ ] 実際のjournal_modeとSQLite版を確認したか。
- [ ] 継続書込と長時間読取の両方でcheckpoint進捗・WALサイズを観測できるか。
- [ ] 通常checkpoint後のファイル再利用と物理縮小を区別しているか。
- [ ] 強制checkpoint時の読み取り停止・待機影響を評価したか。

## 検証方法
隔離fixtureのSQLite DBでWAL modeにし、継続書込と意図的な長時間read transactionを並行させる。読取中にcheckpointが完了しない/進捗が制約され、読取終了後の後続checkpointで完了・領域再利用が進むことを記録する。通常checkpoint後にファイルサイズが小さくならなくても再利用可能な状態なら期待どおりと判定する。参照節: SQLite WAL「Checkpointing」「Concurrency」「Performance Considerations」「The WAL File」「Avoiding Excessively Large WAL Files」「Use of WAL Without Shared-Memory」。実データでは実行しない。

## 関連ナレッジ
なし
