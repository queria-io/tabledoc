---
title: カタログからファイルのひな形を作る
sidebar:
  label: init
description: "tabledoc init: DuckLake のカタログのテーブルと列から、書き手が書き始めるファイルを作ります。"
---

`tabledoc init` は、書き手が書き始めるファイルを作ります。ルートに `tabledoc.yml` が無ければ `tabledoc.yml` を、DuckLake のカタログのテーブルとビューのうちテーブルのファイルが無いものに、列名を並べたテーブルのファイルを書きます。書き手はそこにタイトルと説明を書き足します。

```bash
tabledoc init --ducklake work.sqlite
```

```yaml
# sales/orders.tabledoc.yml
$schema: https://tabledoc.queria.io/schemas/table/v1.json
columns:
- name: order_id
- name: city_code
- name: ordered_at
```

- `--ducklake`: カタログ (既定は `FDL_WORKING`)。`--root`: `tabledoc.yml` のフォルダ (既定は今のフォルダ)。`--schema`: 説明のスキーマ (既定は `_tabledoc`)
- `--name`: `tabledoc.yml` の `name`。既定は、fdl の作業用メタデータについて `fdl status --json` が返す `remote` の URL の最後の部分、無ければカタログのファイル名から拡張子を除いたものです
- 対象のテーブルは `load` が書くものと同じです。カタログのすべてのテーブルとビューのうち、説明のスキーマと、テーブル `dataset`・`schemas`・`tables`・`columns`・`files` を持つスキーマのものを除きます
- `tabledoc.yml` には `$schema` と `name` を書きます。テーブルのファイルには `$schema` と `columns` を書き、列はカタログの順に `name` だけを書きます。ほかのテーブルのファイルと同じく型は書きません
- テーブルのファイルは、テーブルとの対応が決まる場所に書きます ([テーブルとの対応](/ja/spec/files#テーブルとの対応))。dbt のプロジェクトでは、そのテーブルを作るモデルのファイルの隣の `<model>.tabledoc.yml` です (プロジェクトのモデルを `target/manifest.json` から読みます。`--manifest` で変えられます)。それ以外は `<schema>/<table>.tabledoc.yml`、`main` スキーマは `<table>.tabledoc.yml` です。manifest の無い dbt のプロジェクトはエラーです。先に `dbt compile` を実行します
- すでにあるファイルはそのまま残し、無いファイルだけを書きます。テーブルを作ったあとに `init` をもう一度実行すると、新しいテーブルのファイルだけが追加されます。すでにあるファイルがそのテーブルを説明していないときは警告します
- ルートの下のどこかのテーブルのファイルか以前の形式で説明済みのテーブルには、ファイルを書きません。ルートに `tabledoc.yml` か `queria.yml` があるときは `tabledoc.yml` を書きません
- 2 つのテーブルが同じファイルになるとき、tabledoc が読まないフォルダ (`target/` や `.` で始まるフォルダなど) にテーブルのファイルを書くことになるとき、tabledoc が別のテーブルのファイルとして読む場所 (別のモデルのファイルの隣や、名前に `/` を含むテーブル) になるときはエラーで、何も書きません。インストールした dbt のパッケージのモデルのファイルはルートの下に無いので、その隣には書きません
- dbt のプロジェクトでは、モデルのパスの下にテーブルのファイルを書いたときに、`.dbtignore` に `*.tabledoc.yml` が無ければ追加します
- `init` が書いたファイルは `tabledoc validate` を通ります
