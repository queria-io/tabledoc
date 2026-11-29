---
title: Use with DuckLake
sidebar:
  label: DuckLake and FDL
description: Write the description into the _tabledoc tables of a DuckLake catalog, next to the data, and version it with the data.
---

When the data is in a [DuckLake](https://ducklake.select) catalog, tabledoc can write the description into the same catalog, as the tables of the schema `_tabledoc`. A program that reads the data then reads its description with SQL, at the same version.

## Start the files from the catalog

`tabledoc init` writes `tabledoc.yml` and a table file for each table, with its columns by name. Write the titles and descriptions into them.

```bash
tabledoc init --ducklake lake.sqlite
```

## Write the description into the catalog

```bash
tabledoc load --ducklake lake.sqlite
```

`load` checks the files as `validate` does and writes nothing when there are errors. It changes only the rows that differ, so it can run after every build.

```sql
ATTACH 'ducklake:lake.sqlite' AS lake;
SELECT t.table_name, d.title, d.description
FROM lake._tabledoc.tables t
JOIN lake._tabledoc.descriptions d USING (schema_name, table_name)
WHERE d.column_name = '';
```

## Count the data

`tabledoc profile` counts rows, nulls, distinct values and the most common values into three more tables, for readers that search by them.

```bash
tabledoc profile --ducklake lake.sqlite
```

## With FDL

With [FDL](https://fdl.queria.io), `load` writes into the working metadata `fdl clone` makes, and `fdl commit` makes a version that holds the data and its description together. `load` also declares each table's primary key and asset columns to FDL. fdl writes the profiles of each version, so `tabledoc profile` is not used.

```bash
tabledoc load --ducklake work.sqlite --out build/assets
fdl commit work.sqlite -m "Describe the orders" --assets build/assets
```

## Back to files

`tabledoc dump` writes the files of the description a catalog holds.

```bash
tabledoc dump --ducklake lake.sqlite --out description/
```

The tables and each command are defined in [The tables](/spec/ducklake) and the pages under it.
