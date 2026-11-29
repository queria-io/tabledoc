---
title: dbt と使う
sidebar:
  label: dbt
description: dbt のプロジェクトから説明・SQL・系譜を読み、dbt に置き場の無いキーを各モデルの隣に書きます。
---

dbt のプロジェクトでは、tabledoc は dbt が各モデルについて持つ情報を読み、dbt にキーの無い項目を書き足します。dbt の yml には、テストなどビルドに要ることだけを書けば足ります。

## 準備

1. `dbt_project.yml` の隣に `tabledoc.yml` を書きます
2. `.dbtignore` に `*.tabledoc.yml` を追加します。dbt がテーブルのファイルを自分の yml として構文解析しないようにするためです
3. tabledoc の前に `dbt compile` (またはビルド) を実行し、`target/manifest.json` を作ります

```
dbt_project.yml
tabledoc.yml
.dbtignore                      *.tabledoc.yml
models/marts/orders.sql
models/marts/orders.tabledoc.yml
models/marts/orders.md          テーブルのガイド
```

## dbt から読む値

- モデルと列の `description`
- 主キー (`constraints` から)
- 列の `entity`・`dimension`・`granularity` と、セマンティックレイヤーの単純な `metrics`
- 系譜のための SQL (`compiled_code`) と、それが読むテーブル

1 つのキーは 1 か所にだけ書きます。dbt の yml とテーブルのファイルの両方に書いたキーはエラーです。

## テーブルのファイルに書き足す値

`title`・`topics`・`synonyms`・`licenses`・`sources`・`documents`・列の `title` など、dbt に無いキーは、モデルの `.sql` の隣の `<model>.tabledoc.yml` に書きます。

```yaml
# models/marts/orders.tabledoc.yml
$schema: https://tabledoc.queria.io/schemas/table/v1.json
title: 注文
columns:
  - name: city_code
    title: 市区町村コード
```

## CI で実行する

```bash
dbt compile
tabledoc validate --strict
```

決まりの全体は [dbt のプロジェクト](/ja/spec/dbt)にあります。
