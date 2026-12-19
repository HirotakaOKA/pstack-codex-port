---
id: RES-002
title: 段階リリースを比較評価して進める
category: reliability
tags: [release, canary, rollback]
applicability: [本番サービス, 継続デリバリー, 構成変更]
severity: high
status: reviewed
sources:
  - title: Canarying Releases - Google SRE Workbook
    url: https://sre.google/workbook/canarying-releases/
  - title: Pre-production Checklist - Mercari Production Readiness Checklist
    url: https://github.com/mercari/production-readiness-checklist/blob/master/docs/references/pre-production-checklist.md
---

# 段階リリースを比較評価して進める

## 概要
Google SRE Workbook はカナリアを、変更をサービスの一部に時間限定で出し、その結果を評価して全体展開を判断する方法として説明する。デプロイ単位の影響を観測し、続行・停止・ロールバックの条件を先に用意する。Mercari の pre-production checklist では「Gradual deploy」と「Automated rollback」が Maintainability 節の確認項目として掲載される。確認日: 2026-12-19。

## 問題・リスク
全体へ一度に展開すると、変更由来の欠陥が広い利用者へ同時に届く。少数への展開では全体集計上の異常が薄まるため、control群との比較が必要になる。比較対象や停止条件がなければ「段階的に出した」だけでリスクを評価できない。

## 発生条件・適用範囲
本番サービスのバイナリ、設定、データなどを段階展開できる環境に適用する。トラフィックを分けられないバッチや一部の単一利用環境にはそのまま適用できない。カナリアはロールバック可能性、データ互換性、観測手段に依存する。

## 原因・メカニズム
Google SRE Workbook 第16章「Canarying Releases」の「Requirements of a Canary Process」は母集団の一部へ変更を出す方法、良否を評価する過程、リリース手順との統合を挙げる。「Choosing a Canary Population and Duration」は割合・期間をリリース頻度と影響に合わせる注意を示す。Google の worked example は全体エラー率では少数の新版異常が見えにくくなるため、新版とcontrolのバージョン別エラー率を比較し、差が大きい場合は停止・rollbackを検討する。Mercari「Pre-production Checklist」の「Maintainability」節には automated deploy、gradual deploy、automated rollback のチェック項目がある。特定ツールや成熟度区分は一般化しない。

## アンチパターン
- 全利用者の集計だけで、小規模カナリアの異常を判断する。
- 評価指標や停止条件をリリース後に決める。
- ロールバック不能なデータ変更を含めて切戻し可能と誤認する。
- 複数カナリアを重ねて比較信号を汚染させる。

## 推奨対策
制御群と新版群を計測上区別し、バージョン別のSLO関連エラー、遅延、処理結果等を比較する。Googleの例は特に全体集計に埋もれる新版のエラーとcontrolとの率差を示す。対象割合・観測時間・続行/停止条件・責任者を事前に決める。ロールバック手順とデータ互換性を確認し、段階拡大ごとに評価を記録する。

## 例外・トレードオフ
小さい標本では検出力が下がり、長い観測は展開速度を落とす。処理頻度、危険度、影響範囲から妥当な期間を決める。自動判定は評価基準と誤判定時の停止・人への引継ぎを設計してから使う。

## レビュー観点
- [ ] 新版と制御群を計測上区別できるか。
- [ ] 続行・停止・ロールバックの判断指標と担当が事前にあるか。
- [ ] 全体平均で小集団の異常を隠さないか。
- [ ] ロールバックとデータ互換性を実際に確認したか。

## 検証方法
隔離環境で既知の正常版・異常版を少数割合へ振り分け、バージョン別エラー・遅延指標が異常を検出し停止条件を発火することを確認する。ロールバック後にデータが読めることも試験する。本番投入はこのテストの範囲外。参照節: Google SRE Workbook 第16章「A Roll Forward Deployment Versus a Simple Canary Deployment」「Choosing a Canary Population and Duration」、Mercari「Pre-production Checklist」の「Maintainability」節（Automated deploy / Gradual deploy / Automated rollback）。

## 関連ナレッジ
[監視を利用者症状に結び付ける](../observability/golden-signals.md)
