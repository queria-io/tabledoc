---
title: dbt のプロジェクト
sidebar:
  label: dbt のプロジェクト
description: "tabledoc が dbt のプロジェクトから読む値と、dbt に無いキーを書く場所を定めます。"
---

ルートに `dbt_project.yml` があると、説明は dbt の manifest (`target/manifest.json`) とテーブルのファイルから合わせて読みます。先に `dbt compile` (またはビルド) を実行してください。manifest が無いときは、警告を出してテーブルのファイルだけを読みます。tabledoc が manifest と `profiles.yml` をどこから探すかは[オプション](/ja/spec/cli#オプション)にあります。

- テーブルは、有効なモデルのうち `materialized` が `table`・`view`・`incremental` のものです。モデルの `schema` と `alias` で名前を決めます。`ephemeral` と無効なモデル、seed・snapshot・テストはテーブルにならないので並べません。説明の無いモデルは dbt が埋める値 (`materialized`・`sql`・`depends_on`・`source_path`) だけで並べます
- dbt にキーがあるものは dbt から読みます。モデルと列の `description`、`constraints` の主キー (`type: primary_key`。モデルか 1 つの列に書いたもの)、列の `entity` (その `name`)・`dimension` (その `type`)・`granularity` とセマンティックレイヤーの simple の `metrics` です
- dbt にキーが無いもの (`title`・`title_reading`・`topics`・`synonyms`・`hidden`・`sources`・`licenses`・`documents`・列の `title` と `asset` など) は、2 つの場所のどちらかに書きます。dbt の yml のモデルと列の `config.meta` か、モデルの `.sql` の隣のテーブルのファイル `<model>.tabledoc.yml` です。テーブルのファイルに書くと、テーブルごとの説明が 1 つのファイルにまとまり、dbt の yml はビルドのことだけになります。`config.meta` は、すでにそこに書いているチームのために読みます
- dbt のキー・`config.meta`・テーブルのファイルは、キーごとに (列はさらに列ごとに) 合わせて読みます。同じキーが 2 か所にあるとエラーです。dbt の空の `description` は書いていないものとして扱います。dbt の `constraints` があるときに `config.meta` やテーブルのファイルに `primary_key` を書いても、エラーです
- 説明を書き換えるプログラムは、そのキーが今ある場所に書きます。まだどこにも無いキーはテーブルのファイルに書き、dbt の yml は書き換えません
- `materialized` はモデルの materialization、`source_path` は `original_file_path`、`sql` は `compiled_code` です。`depends_on` は DuckDB の構文解析で SQL から読みます。ほかのデータセットのテーブルは `<dataset>.<schema>.<table>` と書きます。`<dataset>` は SQL がそのデータセットを ATTACH した名前で、URL は `profiles.yml` の DuckLake の ATTACH から引きます。カタログの URL ですが、カタログが `<dataset>/versions/<version>/metadata.db` の形でデータセットの下に公開されているときはデータセットの URL (`https://…/boj/`) です。Web に無いカタログ (ローカルのファイルやデータベース) には URL がありません。URL にはユーザー名・パスワード・クエリ・フラグメントを残さないので、ATTACH のパスに書いたトークンは公開されません
- ガイドはモデルの `.sql` の隣の同じ名前の `.md` (dbt は docs ブロックの無い `.md` を無視します) か、テーブルの `documents` に並べた `README.md` です

```yaml
models:
  - name: series
    description: 1 行が 1 系列です。
    config:
      meta:
        title: 系列の一覧
    constraints:
      - type: primary_key
        columns: [db, series_code]
    columns:
      - name: db
        description: databases の db と同じ
        dimension: categorical
        config:
          meta: {title: DB 名}
```

dbt で作らないテーブル (Python で作るものなど) は、同じプロジェクトの中でもテーブルのファイルで書きます。
