---
id: DOTNET-001
title: "所有するIDisposableリソースを明示的に解放する"
category: dotnet
tags: [dotnet, dispose, resources]
applicability: [.NETでIDisposableを所有する型]
severity: medium
status: reviewed
sources:
  - title: Implement a Dispose method - .NET documentation
    url: https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/implementing-dispose
---

# 所有するIDisposableリソースを明示的に解放する

## 概要
.NETのガベージコレクターは unmanaged resource を解放しないため、自分が所有する同期 `IDisposable` は明示的に解放し、借りた参照は所有者の契約がない限り解放しない必要がある。Microsoft Learn は所有権のカスケード、複数回安全な `Dispose`、基底クラスと SafeHandle の扱いを説明する。確認日: 2026-12-19。

## 問題・リスク
ファイル、ハンドル、接続などの解放が遅れると資源枯渇やロック残留が起こり得る。一方、所有しない共有オブジェクトを勝手に破棄すると、他の利用者が使う資源を無効化する。

## 発生条件・適用範囲
.NETの同期 `IDisposable` を所有するクラスに適用する。`IAsyncDisposable` のみを実装する型は対象外。継承可能か sealed か、managed/unmanaged resourceの所有有無でパターンは異なる。DIコンテナが寿命を管理する場合はその契約に従う。

## 原因・メカニズム
Microsoft Learn「Cascade dispose calls」は所有する子 `IDisposable` の解放と非所有フィールドの例外を示す。「Dispose() and Dispose(bool)」「Implement the dispose pattern」は非sealed型の拡張用パターンと、finalizerを直接実装するケースを限定する。ページ冒頭はDisposeを複数回呼べるべきと説明する。

## アンチパターン
- GCが即時にOS資源を片付けると期待する。
- 所有権がない子オブジェクトをDisposeする。
- 全クラスに機械的にfinalizerを追加する。
- DIが寿命管理するインスタンスをアプリ側でも解放する。

## 推奨対策
作成しライフサイクルを管理する子は所有対象としてDisposeを連鎖する。借りた子は呼出元へ戻すだけとしDisposeしない。所有するリソースのDisposeを複数回呼んでも例外や二重解放がなく、後続呼出しでは追加解放を行わないようにする。継承可能型では現行 .NET ガイドに沿うパターンを使い、直接unmanaged handleを扱う場合はSafeHandleを優先する。

## 例外・トレードオフ
所有しない参照は解放しない。managed objectだけを持つ型にfinalizerは通常不要とMicrosoft資料は説明する。DIのスコープ寿命はコンテナ構成に依存する。

## レビュー観点
- [ ] 各Disposableフィールドが所有物か借用物か明記されているか。
- [ ] 所有物へのDispose再呼出しが追加の解放や例外を起こさず、借用物は使用可能なままか。
- [ ] 不要なfinalizerがなく、unmanaged資源にはSafeHandleを検討したか。
- [ ] DIスコープとDispose責任が重複していないか。

## 検証方法
合成Disposableを使い、所有対象に複数回Disposeして初回だけ資源解放が行われ、後続は例外・二重解放を起こさないことを確認する。借用対象に対する親Dispose後も借用元で使用可能であることを確認する。DI利用時はスコープの管理契約に沿うか点検する。参照節: Microsoft Learn「Cascade dispose calls」「Dispose() and Dispose(bool)」「Implement the dispose pattern」。

## 関連ナレッジ
なし
