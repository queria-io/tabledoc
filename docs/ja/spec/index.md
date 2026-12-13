---
title: 仕様 (v1、draft)
sidebar:
  label: 概要
description: "データセットを説明する語彙と、それを書くファイル、tabledoc の CLI の動作を定めます。"
---

この仕様は draft です。`v1` はまだ固定していないので、キーとその値の決まりは tabledoc のリリースごとに変わることがあります。何が変わったかは[変更履歴](https://github.com/queria-io/tabledoc/blob/main/CHANGELOG.md)に書きます。`v1` は tabledoc 1.0.0 で固定します。それまでは、プロジェクトで使う tabledoc のバージョンを固定してください。

tabledoc は、データセットを人と AI に向けて説明するための規約です。各テーブルと列の意味、ライセンス・出典・作成者、一緒に読むガイドを書きます。書き手は説明を YAML と Markdown のファイルに書き、データを作るコードと一緒に Git で管理します ([ファイル](/ja/spec/files))。dbt のプロジェクトでは、説明の一部を dbt から読みます ([dbt のプロジェクト](/ja/spec/dbt))。

tabledoc はファイルを検査し、読み手に向けて説明を書き出します。

- 1 つの JSON と、その JSON Schema。ほかのプログラムが読みます ([JSON で読む](/ja/spec/json))
- テーブルごとの Markdown。AI アシスタントと人が読みます ([AI のために Markdown を書き出す](/ja/spec/markdown))
- データセットの静的サイト。人は HTML を、AI は Markdown と `llms.txt` を読みます ([静的サイトを書き出す](/ja/spec/site))
- DuckLake のカタログの、スキーマ `_tabledoc` のテーブル。データの隣に置き、データと一緒にバージョン管理します ([テーブル](/ja/spec/ducklake))

tabledoc は、説明する対象を集めるためにデータベースに接続しません。履歴も持ちません。ファイルは Git で管理し、DuckLake のカタログはテーブルをデータと一緒にバージョン管理します (DuckLake のスナップショット、FDL のバージョン)。

`tabledoc` コマンドは参照実装です。

## 仕様が定めるもの

仕様は 2 つの部分に分かれます。

- **形式**: 書き手が書くものとその意味 ([ファイル](/ja/spec/files)、[ガイドと文書](/ja/spec/documents)、[semantic](/ja/spec/semantics)、[識別子](/ja/spec/identifiers)、[dbt のプロジェクト](/ja/spec/dbt)から読むもの) と、ほかのプログラムのための説明の 2 つの形、DuckLake のカタログの[テーブル](/ja/spec/ducklake)と [JSON](/ja/spec/json) です
- **`tabledoc` コマンド**: 参照実装です ([コマンド](/ja/spec/cli)、[Python](/ja/spec/python)、[Markdown](/ja/spec/markdown)、[静的サイト](/ja/spec/site)、DuckLake のカタログの [load](/ja/spec/ducklake/load)・[init](/ja/spec/ducklake/init)・[dump](/ja/spec/ducklake/dump))

## 準拠

- **ファイル**は、`tabledoc.yml` と各テーブルのファイルがそれぞれの JSON Schema に従い、形式のページで「エラー」とした決まりを 1 つも破っていなければ準拠しています。形式のページで警告とした点は助言で、破っても準拠しています。`tabledoc validate` は両方を検査し、ファイルが準拠していれば 0 で終わります
- ファイルを**読むプログラム**は、準拠したファイルから tabledoc と同じ説明を読めれば準拠しています。同じ説明とは、[`tabledoc export --json`](/ja/spec/json) が書く、`description/v1.json` に従う JSON です。ファイルの代わりにその JSON や、テーブルを読んでもかまいません
- **テーブルを書くプログラム**は、`_tabledoc` のテーブルを[テーブル](/ja/spec/ducklake)のページのとおりに書き、それを読むプログラムが同じ説明を読めれば準拠しています
- ほかのものは形式に含みません。コマンドとそのオプション・環境変数、検査結果のコードと文言、終了コード、tabledoc が書く Markdown と静的サイト、FDL との連携です。ほかの実装は独自のやり方でかまいません

## $schema とバージョン

- JSON Schema は tabledoc に同梱し、`https://tabledoc.queria.io/schemas/<種類>/v<n>.json` で配ります。種類は、書き手が書く `dataset` と `table`、`tabledoc export --json` が書く `description` です
- キーを追加するだけなら同じバージョンのままです。tabledoc 1.0.0 で `v1` を固定するまでは、キーの名前を変えたり消したり、値の決まりを狭めたりすることがあります。そのとき tabledoc はこのページのキーだけを読みます。固定した後は、キーの意味を変える・消すときに `v2` にし、tabledoc はしばらく両方を読みます
- 知らない `$schema` のファイルは断り、tabledoc を上げるよう伝えます
