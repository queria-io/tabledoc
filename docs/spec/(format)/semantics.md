---
title: Semantics
sidebar:
  label: Semantics
description: "Identifiers, dimensions and metrics, and the keys kept for other readers."
---

What a column means follows dbt's semantic layer as written from dbt-core 1.12 (on the columns). These are tabledoc's own keys, not one reader's. The values of `granularity` and `agg` are dbt's, and any other is an error.

| Key | Value | Meaning |
| --- | --- | --- |
| `entity` | the name of a code system, such as `corporate_number` or `city` | The column is an identifier: its values come from that code system, so it joins with the columns of other tables and datasets that name the same one. Use a name from [Identifiers](/spec/identifiers) when one fits. Whether it identifies the row is the primary key's to say |
| `dimension` | `categorical` or `time` | A column to filter and group by. `categorical` is a column whose values, from a fixed set, tell what was counted or which kind a row is: an indicator, an industry, an age group, a sex. It is not written on a column of places or organizations, by code or by name (a mesh code, a prefecture name, a company name; a code that joins other tables gets `entity`), nor on a column of true/false. A column of years is `dimension: time`. `time` is a column of dates or periods |
| `granularity` | `nanosecond`, `microsecond`, `millisecond`, `second`, `minute`, `hour`, `day`, `week`, `month`, `quarter` or `year` | How fine a `dimension: time` column is. A fiscal year is `year`; say in the column's `description` when the year starts |
| `metrics` (table) | `[{name, agg, expr, description}]` | How to aggregate. `agg` is `sum`, `max`, `min`, `count`, `count_distinct`, `sum_boolean`, `average`, `median` or `percentile` |

In dbt, `metrics` need the semantic layer (`semantic_model: true` and a time spine). A project that does not use it can still write `entity` and `dimension` on columns.

## Keys for other readers

Keys only one reader uses go under `annotations: {<reader>: {...}}`, in `tabledoc.yml`, a table file or a column. tabledoc does not check them, returns them as written, and does not write them into the tables. A key that any reader can use belongs in tabledoc's vocabulary instead.
