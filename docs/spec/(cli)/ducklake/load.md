---
title: Writing into a DuckLake catalog
sidebar:
  label: load
description: "tabledoc load: check the description and write it into the tables of a DuckLake catalog."
---

`tabledoc load` checks the description as `validate` does, then writes it into the [tables](/spec/ducklake) of a [DuckLake](https://ducklake.select) catalog: those of the schema `_tabledoc`, unless `--schema` names another. With fdl, the catalog is the working metadata `fdl clone` makes, and `fdl commit` makes a version of it.

```bash
tabledoc load --ducklake work.sqlite --out build/assets
fdl commit work.sqlite -m "..." --assets build/assets
```

- `--ducklake`: the catalog (default: `FDL_WORKING`). `--data-path`: where new data files go (default: `FDL_DATA_PATH`, else the `data_path` that `fdl status --json` gives for fdl's working metadata). Data files over HTTP are read with DuckDB's secrets; when the catalog is fdl's working metadata and `FDL_TOKEN` is set, the token is sent to the `remote` that `fdl status --json` gives and the URLs under it, so a private dataset's files can be read. With `FDL_TOKEN_URL` set, it is sent only when that `remote` is under it
- `--schema`: the schema to write into (default: `_tabledoc`)
- In a dbt project with no manifest, `load` gives info instead of a warning when the catalog has a table dbt built (one with a `source_path`), the description has no `sql`, and it describes each such table, since it keeps their SQL
- `--out`: also write the folder `fdl commit --assets` takes: each file of the `files` table under `files/<path>`. With `--assets <folder>`, the files below it (those of the build's asset columns) are linked under `data/`. The folder has to be empty or written by an earlier `load`, and outside `.fdl/`, which only fdl writes
- In a schema with `hidden: true`, all its tables and views get `tables.hidden` set to true, including those without a description
- `--hide-undescribed`: the catalog's tables and views that have no description get a row in `tables` with `hidden` true, and so does a table dbt built that the author described nowhere (only its SQL is known). The tables of the schema written into, and of each schema that holds the tables `dataset`, `schemas`, `tables`, `columns` and `files` (one an earlier load wrote into), get none
- A described table or column, a primary key column, or a table a distribution holds, that is not in the catalog is an error, and so is an `asset` column that is not `varchar`. Names match without regard to case, as in DuckDB, and are written as the catalog spells them
- A value its column cannot hold, and a row that refers to a row that is not there, are errors. The files' rules (`issued` is a date, say) are checked first, as `validate` checks them
- On an error (with `--strict`, a warning) nothing is written
- Rows are added, changed and removed by their primary key, so a load changes only the cells that differ. Without a dbt build (no `sql` in the description), each table keeps the `sql`, `source_path` and `table_dependencies` the catalog holds
- `source_path` is the path of the file that defines the table, from the root of `repository` (dbt's `original_file_path`, under the folder of `tabledoc.yml` in the Git working copy), and `sql` is the SQL that made it; both are NULL where they are not known. Whether it is a table or a view is not written: the catalog holds that
- A view's row has no `sql` and no `table_dependencies`: the metadata holds the view's SQL
- `repository` is `repository` in `tabledoc.yml`, else Git's `origin` as https
- The tables an earlier tabledoc wrote that are not of the format (`texts`) are dropped, and so are the columns of the format's tables that are not. Other tables of the schema are left as they are
- When the catalog is the working metadata `fdl clone` made (the folder `<catalog>.fdl` is beside it), `load` declares to FDL what it reads of the tables, with `fdl table` and `fdl dependency add`, which have to be on `PATH` (fdl-cli 0.44 or later): each table's `primary_key` and the asset columns (those whose `asset` is true) (a view has neither), no profile for each table and view whose `hidden` is true and a profile for each other table described, the other datasets the SQL reads (from dbt's `profiles.yml`) as dependencies, those whose URL is a dataset's (ending in `/`), and the keys of these tables with `files.sha256` as an asset column and no profile. It runs only what differs from `fdl table --json` and `fdl dependency list --json`, and leaves what the description does not say as FDL has it
- tabledoc writes no comments (`COMMENT ON`)
