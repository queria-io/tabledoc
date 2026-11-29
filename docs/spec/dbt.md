---
title: dbt projects
sidebar:
  label: dbt projects
description: "What tabledoc reads from a dbt project, and where the keys dbt does not have are written."
---

When the root has `dbt_project.yml`, tabledoc reads `target/manifest.json` (`--manifest` changes it). Run `dbt compile` (or a build) first; without a manifest, tabledoc warns and reads only the table files. `load` gives this as info instead when the catalog has a table dbt built (one with a `source_path`), the description has no `sql`, and it describes each such table, since it keeps their SQL.

- The tables are the enabled models materialized as `table`, `view` or `incremental`, under the model's `schema` and `alias`. Ephemeral and disabled models, seeds, snapshots and tests make no table, so they are not listed. A model with no description is listed with what dbt fills in only (`materialized`, `sql`, `depends_on`, `source_path`)
- What dbt has a key for is read from dbt: the model's and the columns' `description`, the primary key from `constraints` (`type: primary_key`, on the model or on one column), and semantics from the columns' `entity` (its `name`), `dimension` (its `type`) and `granularity` and the semantic layer's simple `metrics`
- What dbt has no key for (`title`, `title_reading`, `topics`, `synonyms`, `hidden`, `sources`, `licenses`, `documents`, a column's `title` and `asset`, and so on) is added in either of two places: `config.meta` of the model and of each column in dbt's yml, or the table file `<model>.tabledoc.yml` next to the model's `.sql`. The table file keeps each table's description in a file of its own and dbt's yml to the build; `config.meta` is read for teams that already write there
- dbt's own keys, `config.meta` and the table file are read together, key by key (and column by column, key by key). A key written in two of them is an error: an empty `description` in dbt counts as not written, and `primary_key` in `config.meta` or a table file beside dbt's `constraints` is an error too
- A program that changes the description writes each key where it is now, and a key that is not written yet into the table file, so it never rewrites dbt's yml
- `materialized` is the model's materialization, `source_path` its `original_file_path`, and `sql` its `compiled_code`. `depends_on` is read from it by DuckDB's parser. A table of another dataset is written `<dataset>.<schema>.<table>`, where `<dataset>` is the name the SQL attaches it under; its URL comes from the DuckLake ATTACHes in `profiles.yml` (`--profiles`, else `DBT_PROFILES_DIR`, else the root)
- A guide is the `.md` with the same name next to the model's `.sql` (dbt ignores `.md` files without a docs block), or one of the table's `documents` named `README.md`

```yaml
models:
  - name: series
    description: One row is one series.
    config:
      meta:
        title: Series
    constraints:
      - type: primary_key
        columns: [db, series_code]
    columns:
      - name: db
        description: The same as db in databases
        dimension: categorical
        config:
          meta: {title: Database}
```

A table dbt does not build (one made in Python, say) is described with a table file, in the same project.
