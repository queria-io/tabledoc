---
title: Starting the files from a catalog
sidebar:
  label: init
description: "tabledoc init: write the files an author starts from, with the tables and columns of a DuckLake catalog."
---

`tabledoc init` writes the files an author starts from: `tabledoc.yml` when the root has none, and a table file for each table and view of a DuckLake catalog that has none, with its columns by name. The author then writes the titles and descriptions into them.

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

- `--ducklake`: the catalog (default: `FDL_WORKING`). `--root`: the folder of `tabledoc.yml` (default: here). `--schema`: the description's schema (default: `_tabledoc`)
- `--name`: the dataset's `name` in `tabledoc.yml`. Default: the last part of the URL of the `remote` that `fdl status --json` gives for fdl's working metadata, else the catalog's file name without its extension
- The tables are those `load` writes: every table and view of the catalog but those of the description's schema and of each schema that holds the tables `dataset`, `schemas`, `tables`, `columns` and `files`
- `tabledoc.yml` gets `$schema` and `name`. A table file gets `$schema` and `columns`, each with its `name`, in the catalog's order. Types are not written, as in any table file
- Each table file is at the place that decides its table ([which table](/spec/files#which-table)): in a dbt project, `<model>.tabledoc.yml` beside the file of the model that makes it (the project's models in `target/manifest.json`, `--manifest` changes it); else `<schema>/<table>.tabledoc.yml`, or `<table>.tabledoc.yml` for the `main` schema. A dbt project without a manifest is an error: run `dbt compile` first
- A file already there is left as it is, so `init` can run again after new tables are made. It writes only the files that are missing, and warns of a file already there that does not describe the table it would be for
- A table described already, in a table file anywhere under the root or in the older format, gets no file. `tabledoc.yml` is not written when the root has `tabledoc.yml` or `queria.yml`
- Two tables that would get the same file, a table file that would be in a folder tabledoc does not read (such as `target/` or a hidden folder), and a table file that tabledoc would read as another table (beside the file of another model, or for a name with `/` in it), are errors, and nothing is written. Models of installed dbt packages are not placed beside their files, which are not under the root
- In a dbt project, `*.tabledoc.yml` is added to `.dbtignore` when a table file is written under a model path and `.dbtignore` does not list it
- What `init` wrote passes `tabledoc validate`
