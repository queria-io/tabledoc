---
title: Use with dbt
sidebar:
  label: dbt
description: Read descriptions, SQL and lineage from a dbt project, and write the keys dbt has no place for next to each model.
---

In a dbt project, tabledoc reads what dbt already knows about each model and adds what dbt has no key for. dbt's yml can keep to what the build needs, such as tests.

## Set up

1. Write `tabledoc.yml` next to `dbt_project.yml`
2. Add `*.tabledoc.yml` to `.dbtignore`, so that dbt does not parse the table files as its own yml
3. Run `dbt compile` (or a build) before tabledoc, so that `target/manifest.json` is there

```
dbt_project.yml
tabledoc.yml
.dbtignore                      *.tabledoc.yml
models/marts/orders.sql
models/marts/orders.tabledoc.yml
models/marts/orders.md          the table's guide
```

## What comes from dbt

- The model's and the columns' `description`
- The primary key, from `constraints`
- `entity`, `dimension` and `granularity` on the columns, and the semantic layer's simple `metrics`
- The SQL (`compiled_code`) and the tables it reads, for the lineage

Write a key in one place only. A key written both in dbt's yml and in the table file is an error.

## What the table file adds

`title`, `topics`, `synonyms`, `licenses`, `sources`, `documents`, a column's `title` and the other keys dbt does not have go in `<model>.tabledoc.yml`, next to the model's `.sql`:

```yaml
# models/marts/orders.tabledoc.yml
$schema: https://tabledoc.queria.io/schemas/table/v1.json
title: Orders
columns:
  - name: city_code
    title: City code
```

## In CI

```bash
dbt compile
tabledoc validate --strict
```

The full rules are in [dbt projects](/spec/dbt).
