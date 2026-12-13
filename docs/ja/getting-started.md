---
title: はじめての説明
sidebar:
  order: 2
description: 1 つのテーブルを YAML と Markdown で説明し、検査して Markdown に書き出します。
---

このページでは、テーブル `sales.orders` を 1 つ説明し、検査して Markdown に書き出します。データベースは要りません。

## インストール

```bash
uv tool install tabledoc   # または: pip install tabledoc
```

## データセットを説明する

データセットのフォルダを作り、その中に `tabledoc.yml` を書きます。

```yaml
# tabledoc.yml
$schema: https://tabledoc.queria.io/schemas/dataset/v1.json
name: shop
title: ネットショップの売上
description: ネットショップの注文です。
language: ja
licenses: [CC-BY-4.0]
```

## テーブルを説明する

ファイル `sales/orders.tabledoc.yml` は、スキーマ `sales` のテーブル `orders` を説明します。ファイルの名前と置き場所で、どのテーブルかが決まります。

```yaml
# sales/orders.tabledoc.yml
$schema: https://tabledoc.queria.io/schemas/table/v1.json
title: 注文
description: 1 行が 1 件の注文です。
primary_key: [order_id]
columns:
  - name: order_id
    title: 注文 ID
  - name: city_code
    title: 市区町村コード
    entity: city
  - name: ordered_at
    title: 注文日時
    dimension: time
    granularity: day
```

`entity: city` は、列が市区町村コードを持つことを示します。同じ `entity` を持つほかのテーブルの列と結合できます。読み手がテーブルを使うときに知っておくべきことは、隣のガイド `sales/orders.md` に書きます。

```markdown
キャンセルされた注文も残し、`status` を `cancelled` にしています。
```

## 検査する

```bash
tabledoc validate
```

エラーと警告を表示し、エラーがあると終了コード 1 で終わります。CI で実行すると、形式に合わない説明はテストと同じように失敗します。カタログは読まないため、説明したテーブルと列があるかは `tabledoc load` が検査します。

## 書き出す

```bash
tabledoc export --markdown ai-docs/
```

`ai-docs/` に、データセットの `README.md`、`sales/README.md`、`sales/orders/README.md` ができます。列は表になり、その下にガイドが入ります。このフォルダを AI アシスタントに渡すか、データと一緒に公開します。

## 次に読むページ

- dbt のプロジェクトでは、説明・SQL・系譜を dbt から読みます: [dbt と使う](/ja/guides/dbt)
- データが DuckLake のカタログにあるときは、説明をデータの隣に書けます: [DuckLake と使う](/ja/guides/ducklake)
- すべてのキーは[仕様](/ja/spec/files)にあります
