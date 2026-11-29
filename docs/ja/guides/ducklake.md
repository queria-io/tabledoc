---
title: DuckLake と使う
sidebar:
  label: DuckLake と FDL
description: 説明を DuckLake のカタログの _tabledoc のテーブルとしてデータの隣に書き、データと一緒にバージョン管理します。
---

データが [DuckLake](https://ducklake.select) のカタログにあるとき、tabledoc は説明を同じカタログのスキーマ `_tabledoc` のテーブルとして書けます。データを読むプログラムは、同じバージョンの説明を SQL で読めます。

## カタログからファイルのひな形を作る

`tabledoc init` は、`tabledoc.yml` と、テーブルごとに列名を並べたテーブルのファイルを作ります。そこに題と説明を書きます。

```bash
tabledoc init --ducklake lake.sqlite
```

## 説明をカタログに書く

```bash
tabledoc load --ducklake lake.sqlite
```

`load` は `validate` と同じ検査をし、エラーがあれば何も書きません。違う行だけを書き換えるので、ビルドのたびに実行できます。

```sql
ATTACH 'ducklake:lake.sqlite' AS lake;
SELECT t.table_name, d.title, d.description
FROM lake._tabledoc.tables t
JOIN lake._tabledoc.descriptions d USING (schema_name, table_name)
WHERE d.column_name = '';
```

## データを数える

`tabledoc profile` は、行数・NULL の数・異なる値の数・多い値を数えて、さらに 3 つのテーブルに書きます。その値で検索する読み手のためのものです。

```bash
tabledoc profile --ducklake lake.sqlite
```

## FDL と使う

[FDL](https://fdl.queria.io/ja) では、`load` は `fdl clone` が作る作業用メタデータに書き、`fdl commit` がデータと説明を一緒に持つバージョンを作ります。`load` は各テーブルの主キーとアセットの列も FDL に宣言します。各バージョンのプロファイルは fdl が書くので、`tabledoc profile` は使いません。

```bash
tabledoc load --ducklake work.sqlite --out build/assets
fdl commit work.sqlite -m "注文の説明を書く" --assets build/assets
```

## ファイルに戻す

`tabledoc dump` は、カタログが持つ説明をファイルに書きます。

```bash
tabledoc dump --ducklake lake.sqlite --out description/
```

テーブルと各コマンドは[テーブル](/ja/spec/ducklake)とその下のページで定めています。
