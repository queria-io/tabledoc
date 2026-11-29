---
title: The tables
sidebar:
  label: The tables
description: "The tables of the schema _tabledoc that hold the description in a DuckLake catalog, grouped by role."
---

The description as tables: those of one schema, `_tabledoc`, in the DuckLake catalog that holds the data. `tabledoc load` writes them, and `tabledoc dump` writes the files back from them. They are in third normal form: every cell holds one value (no lists, structs or JSON), and each fact is in one row of one table.

- `schema_name`, `table_name` and `column_name` name what a row is about. A part that does not apply is `''`: a row about the dataset has all three `''`, a row about a schema has `table_name` and `column_name` `''`, and a row about a table has `column_name` `''`
- A column that refers to a row of another table is named `<the other table, singular>_<its key>`: `license_id`, `source_id`, `contributor_id`
- Table names are plural, but `dataset`, which has one row for each key
- The database has no foreign keys for them. A writer checks that each row refers to rows that are there
- The tables hold only the description as it is now. The catalog keeps the earlier versions
- `descriptions`, `topics` and `synonyms` are about the dataset, a schema, a table or a column. `table_licenses`, `table_sources` and `table_areas` are about the dataset or a table
- `position` keeps the order they are written in, from 0
- A column that holds a date or a number in the files (`issued`, `temporal_start`) holds it as text
- `files` names each document and what it links to by its sha256. The files themselves are stored by the catalog or beside it (with FDL, as the dataset's assets)
- A table has a row in `columns` for each column described and each column of its primary key
- Whether a column holds the path of a file (`asset`) is not in these tables. The catalog holds it (with FDL, as a declaration)

## What is described

The dataset, its schemas, tables and columns, and how a table is aggregated.

| Table | Primary key | Other columns |
| --- | --- | --- |
| `dataset` | `key` | `value`. The keys are `name`, `language`, `homepage`, `repository`, `issued` (`YYYY-MM-DD`), `update_frequency`, `image` (a `path` of `files`), `temporal_start` and `temporal_end` |
| `schemas` | `schema_name` | |
| `tables` | `schema_name`, `table_name` | `hidden` (`false` unless the description says `true`), `temporal_start`, `temporal_end`, `sql`, `source_path` |
| `columns` | `schema_name`, `table_name`, `column_name` | `key_position` (the column's place in the primary key, from 0; NULL when it is not in it), `entity` (the name of the code system its values come from, such as `city`), `dimension` (`categorical` or `time`), `granularity` |
| `metrics` | `schema_name`, `table_name`, `metric_name` | `agg`, `expr`, `description` |

## Text

Titles, descriptions and the words people search by, in each language.

| Table | Primary key | Other columns |
| --- | --- | --- |
| `descriptions` | `schema_name`, `table_name`, `column_name`, `language` | `title`, `title_reading`, `description` |
| `topics` | `schema_name`, `table_name`, `column_name`, `language`, `topic` | |
| `synonyms` | `schema_name`, `table_name`, `column_name`, `language`, `synonym` | |

## Rights and sources

Licenses, sources, contributors and distributions, and which table each applies to.

| Table | Primary key | Other columns |
| --- | --- | --- |
| `licenses` | `id` | `url`, `title`, `commercial_use`, `share_alike`, `attribution_required` |
| `table_licenses` | `schema_name`, `table_name`, `license_id` | `position` |
| `sources` | `id` | `title`, `url` |
| `table_sources` | `schema_name`, `table_name`, `source_id` | `position` |
| `contributors` | `id` | `title`, `url`, `position` |
| `contributor_roles` | `contributor_id`, `role` | |
| `distributions` | `id` | `title`, `url`, `format`, `position` |

## Coverage, lineage and files

The areas a table covers, the tables it reads, and the documents.

| Table | Primary key | Other columns |
| --- | --- | --- |
| `table_areas` | `schema_name`, `table_name`, `area` | `position` (the areas of `spatial_coverage`) |
| `table_dependencies` | `schema_name`, `table_name`, `depends_on` | (a table this dataset holds is `<schema>.<table>`, one of another `<dataset>.<schema>.<table>`) |
| `files` | `path` | `sha256`, `bytes`, `media_type` ([the files in the dataset](/spec/documents#paths-in-the-dataset)) |

## How each table was built

Three parts of the tables say how a table was built, not what it means: `tables.sql`, `tables.source_path` and `table_dependencies`. People do not write them; a tool fills them in from the build (from dbt's manifest, by `tabledoc load`). A reader shows them as a table's lineage, and a build can compare `sql` with the last version's to skip a table whose SQL did not change.

## Profiles

Three more tables hold what was counted in the data, so that readers can search by it. They are optional. People do not write them; a program counts them from the data (the column statistics of DuckLake or Iceberg, or an SQL query) and writes them again when the data changes, without merging (`tabledoc profile` does this for a DuckLake catalog). They hold what [an FDL profile](https://fdl.queria.io/spec/versions#profiles) holds, under the same names.

| Table | Primary key | Other columns |
| --- | --- | --- |
| `table_profiles` | `schema_name`, `table_name` | `rows` |
| `column_profiles` | `schema_name`, `table_name`, `column_name` | `null_count`, `distinct_count`, `min`, `max` (as text) |
| `column_values` | `schema_name`, `table_name`, `column_name`, `value` | `count`: the rows that hold the value. Every value of a column with 2,000 distinct values or fewer, else its 10 most common |

With FDL, each version has these profiles as FDL's own files, and these tables are not written. Searching across datasets is the reader's work: it gathers the tables of each dataset into an index of its own.
