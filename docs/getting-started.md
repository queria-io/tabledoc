---
title: Getting started
sidebar:
  order: 2
description: Describe one table in YAML and Markdown, check it, and write it out as Markdown.
---

This page describes one table, `sales.orders`, checks the description and writes it out as Markdown. It needs no database.

## Install

```bash
uv tool install tabledoc   # or: pip install tabledoc
```

## Describe the dataset

Make a folder for the dataset and write `tabledoc.yml` in it:

```yaml
# tabledoc.yml
$schema: https://tabledoc.queria.io/schemas/dataset/v1.json
name: shop
title: Shop sales
description: The orders of an online shop.
language: en
licenses: [CC-BY-4.0]
```

## Describe a table

The file `sales/orders.tabledoc.yml` describes the table `orders` of the schema `sales`. Its name and place decide which table it is.

```yaml
# sales/orders.tabledoc.yml
$schema: https://tabledoc.queria.io/schemas/table/v1.json
title: Orders
description: One row is one order.
primary_key: [order_id]
columns:
  - name: order_id
    title: Order ID
  - name: city_code
    title: City code
    entity: city
  - name: ordered_at
    title: Ordered at
    dimension: time
    granularity: day
```

`entity: city` says the column holds city codes, so it joins with the columns of other tables that say the same. Write what a reader has to know to use the table in the guide beside it, `sales/orders.md`:

```markdown
Cancelled orders are kept, with `status` set to `cancelled`.
```

## Check it

```bash
tabledoc validate
```

It prints the errors and warnings, and exits with 1 when there are errors. Run it in CI so that a description that breaks the format fails like a test. It reads no catalog: `tabledoc load` checks that the tables and columns described are there.

## Write it out

```bash
tabledoc export --markdown ai-docs/
```

`ai-docs/` gets `README.md` for the dataset, `sales/README.md` and `sales/orders/README.md`, with the columns as a table and the guide below them. Hand the folder to an AI assistant, or publish it with the data.

## Next

- In a dbt project, tabledoc reads descriptions, SQL and lineage from dbt: [Use with dbt](/guides/dbt)
- With the data in a DuckLake catalog, the description can be written next to it: [Use with DuckLake](/guides/ducklake)
- The [specification](/spec/files) lists every key
