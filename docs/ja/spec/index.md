---
title: 仕様 (v1)
sidebar:
  label: 概要
description: "データセットを説明する語彙と、それを書くファイル、tabledoc の CLI の動作を定めます。"
---

tabledoc は、データセットを人と AI に向けて説明するための規約です。各テーブルと列の意味、ライセンス・出典・作成者、一緒に読むガイドを書きます。書き手は説明を YAML と Markdown のファイルに書き、データを作るコードと一緒に Git で管理します ([ファイル](/ja/spec/files))。dbt のプロジェクトでは、説明の一部を dbt から読みます ([dbt のプロジェクト](/ja/spec/dbt))。

tabledoc はファイルを検査し、読み手に向けて説明を書き出します。

- 1 つの JSON と、その JSON Schema。ほかのプログラムが読みます ([JSON で読む](/ja/spec/json))
- テーブルごとの Markdown。AI アシスタントと人が読みます ([AI のために Markdown を書き出す](/ja/spec/markdown))
- データセットの静的サイト。人は HTML を、AI は Markdown と `llms.txt` を読みます ([静的サイトを書き出す](/ja/spec/site))
- DuckLake のカタログの、スキーマ `_tabledoc` のテーブル。データの隣に置き、データと一緒にバージョン管理します ([テーブル](/ja/spec/ducklake))

tabledoc は、説明する対象を集めるためにデータベースに接続しません。履歴も持ちません。ファイルは Git で管理し、DuckLake のカタログはテーブルをデータと一緒にバージョン管理します (DuckLake のスナップショット、FDL のバージョン)。

`tabledoc` コマンドは参照実装です。

## コマンド

- `tabledoc init`: DuckLake のカタログのテーブルと列から、書き手が書き始めるファイルを作ります ([カタログからファイルのひな形を作る](/ja/spec/ducklake/init))
- `tabledoc validate`: 書き手のファイルを検査します
- `tabledoc load`: 検査してから、説明を DuckLake のカタログのテーブルに書きます ([DuckLake のカタログに書く](/ja/spec/ducklake/load))
- `tabledoc dump`: カタログが持つ説明のファイルを書きます ([カタログからファイルを書く](/ja/spec/ducklake/dump))
- `tabledoc export --json`: 検査してから、説明を 1 つの JSON として書き出します ([JSON で読む](/ja/spec/json))
- `tabledoc export --markdown`: 検査してから、テーブルごとに 1 つの Markdown として書き出します ([AI のために Markdown を書き出す](/ja/spec/markdown))
- `tabledoc export --site`: 検査してから、人と AI が読むデータセットの静的サイトを書き出します ([静的サイトを書き出す](/ja/spec/site))

エラーがあると終了コード 1 (`--strict` では警告も)、ファイルやカタログを読み書きできないときは 2 で終わります。

## $schema とバージョン

- JSON Schema は tabledoc に同梱し、`https://tabledoc.queria.io/schemas/<種類>/v<n>.json` で配ります。種類は、書き手が書く `dataset` と `table`、`tabledoc export --json` が書く `description` です
- キーを追加するだけなら同じバージョンのままです。`v1` を固定するまでは、キーの名前を変えたり消したりすることがあります。そのとき tabledoc はこのページのキーだけを読みます。固定した後は、キーの意味を変える・消すときに `v2` にし、tabledoc はしばらく両方を読みます
- 知らない `$schema` のファイルは断り、tabledoc を上げるよう伝えます
