---
id: PERF-001
title: 依存先へのI/O往復を増やし過ぎない
category: performance
tags: [io, latency, database]
applicability: [データベースアクセス, HTTP API, リモートI/O]
severity: medium
status: reviewed
sources:
  - title: Chatty I/O antipattern - Azure Architecture Center
    url: https://learn.microsoft.com/en-us/azure/architecture/antipatterns/chatty-io/
---

# 依存先へのI/O往復を増やし過ぎない

## 概要
Azure Architecture Center は、多数の小さな I/O 要求が累積し性能や応答性を悪化させる状態を Chatty I/O と説明する。往復をまとめる変更は、データ量、部分失敗、整合性と併せて測る。確認日: 2026-12-19。

## 問題・リスク
ネットワークやストレージの遅延が要求ごとに累積し、要求回数が件数に伴って増えると応答時間と依存先負荷が悪化する。一括化しすぎれば過剰転送や長時間ロックを招く。

## 発生条件・適用範囲
DB、HTTP API、ファイル等の境界を越えるI/Oに適用する。ローカル関数呼出しを一律減らす話ではない。低頻度で測定上問題のない操作では単純さを優先できる。

## 原因・メカニズム
Azure「Problem description」は個別DB要求、ORMの暗黙N+1、1論理操作の複数HTTP要求を例示する。「How to fix the problem」は大きく少ない要求を提案し、「Considerations」は取得量、ロック、バッファ損失を考慮させる。呼び出し数だけを最適化指標にしない。

## アンチパターン
- 一覧の各行ごとに関連データを取得する。
- 一つの操作に必要な属性を別々のAPI往復で集める。
- ORMの遅延ロードで増える要求数を測らない。
- 往復を減らすため全件・全列を取得する。

## 推奨対策
代表操作の呼出し数、転送量、遅延を計測し、必要な列・関係に限るクエリやバッチを検討する。書込み集約では部分失敗、原子性、ロック、複数ストアの整合性を決める。メモリバッファのクラッシュ時損失も評価する。

## 例外・トレードオフ
利用者が一属性しか使わない場合、専用要求が効率的なこともある。応答サイズ、メモリ、ロック、競合を測定結果と利用形態で判断する。

## レビュー観点
- [ ] ループ内I/O、N+1、操作あたり要求数を計測したか。
- [ ] 件数増加に対する要求数・遅延の推移が分かるか。
- [ ] 集約後のサイズ、部分失敗、原子性、ロックを扱うか。
- [ ] 取得を必要データに絞り、バッファ損失を考慮したか。

## 検証方法
ローカルDB/スタブAPIで複数の固定件数を用意し、呼び出し数、転送量、応答時間、内容を比較する。要求が意図した上限内で結果が保たれることを期待する。参照節: Azure「Problem description」「How to fix the problem」「Considerations」「How to detect the problem」。

## 関連ナレッジ
なし
