---
title: Files
sidebar:
  label: Files
description: "tabledoc.yml, the table files, which table a file describes, licenses, sources, contributors and languages."
---

Paths are relative to the folder that holds `tabledoc.yml` (the root).

```
tabledoc.yml              the dataset (the name is fixed)
README.md                 the dataset's overview (optional)
<schema>/<table>.tabledoc.yml   a table
<schema>/<table>.md             the table's guide (optional)
```

One table is described in one file, and its name and place decide which table. Every other document is listed by path under `documents` ([guides and documents](/spec/documents)), so it can be kept anywhere under the root.

In a dbt project, a table file sits next to its model's `.sql` instead: `<model>.tabledoc.yml` and `<model>.md` beside `<model>.sql`. dbt's yml can keep to what the build needs, such as tests ([dbt projects](/spec/dbt)).

Folders whose name starts with `.`, and `target/`, `dbt_packages/`, `node_modules/` and `.venv/`, are not read.

## tabledoc.yml

The description of one dataset.

```yaml
$schema: https://tabledoc.queria.io/schemas/dataset/v1.json
name: boj
title: Bank of Japan time-series statistics
title_reading: ニチギンジケイレツトウケイ
description: Every statistic on the Bank of Japan's time-series data search site.
language: en
topics: [Bank of Japan, interest rates, prices]
synonyms: [BOJ statistics]
update_frequency: irregular
licenses:
  - id: boj-copyright
    title: Bank of Japan copyright and disclaimer
    url: https://www.boj.or.jp/en/about/copyright.htm
sources:
  - id: search-site
    title: Bank of Japan time-series data search site
    url: https://www.stat-search.boj.or.jp/
contributors:
  - id: boj
    title: Bank of Japan
    url: https://www.boj.or.jp/
    roles: [rightsHolder]
distributions:
  - id: csv
    title: All series as CSV
    url: https://example.com/boj/series.csv
    format: text/csv
    tables: [timeseries.series]
spatial_coverage: [JP]
image: docs/cover.png
schemas:
  - name: timeseries
    title: Time series
  - name: staging
    hidden: true
documents:
  - docs/methodology.md
```

| Key | Required | Meaning |
| --- | --- | --- |
| `$schema` | yes | The format and its version |
| `name` | yes | The dataset's name: `^[a-z0-9](?:[a-z0-9._-]*[a-z0-9])?$` |
| `title`, `title_reading`, `description`, `topics`, `synonyms`, `homepage`, `language`, `issued`, `update_frequency` | | `title_reading` is how the title is read (its kana in Japanese, say); `synonyms` are other names people search for it by; `homepage` is the dataset's web page, other than its repository (left out when it has none); `language` is a BCP 47 tag, the language of the text written without one ([languages](/spec/files#languages)); `issued` is a date on the calendar, `YYYY-MM-DD` (`2026-02-30` and `2026/12/01` are errors); `update_frequency` is `continuous`, `daily`, `weekly`, `monthly`, `quarterly`, `yearly` or `irregular` |
| `repository` | | The URL of the repository of the dataset's source code, such as `https://github.com/queria-io/dataset-boj`. When it is left out, a writer of the tables may take it from Git ([load](/spec/ducklake/load) takes `origin`) |
| `licenses`, `sources`, `contributors`, `distributions`, `temporal_coverage`, `spatial_coverage` | | [Licenses, sources and contributors](/spec/files#licenses-sources-and-contributors), [coverage](/spec/files#coverage). Written in a table file, `licenses`, `sources` and the coverage are that table's alone |
| `image` | | The path of an image that stands for the dataset. It is sent with the documents and keeps its path under the root |
| `schemas` | | `name`, `title`, `title_reading`, `description`, `topics`, `synonyms`, `hidden`, `documents` (the schema's documents) |
| `documents` | | Paths of the dataset's documents |
| `annotations` | | Keys for other readers, by the reader's name ([keys for other readers](/spec/semantics#keys-for-other-readers)) |

Set `schemas[].hidden: true` to omit all tables and views in that schema from lists and search. A table’s `hidden: false` does not override the schema. The data remains available to SQL.

## Table files

The description of one table. A table file is a YAML file named `<table>.tabledoc.yml` whose `$schema` is `https://tabledoc.queria.io/schemas/table/v1.json`. Other YAML files (dbt's yml, say) are not read as table files. The keys follow one entry of dbt's `models:`; keys dbt does not have (`title`, `primary_key`, `sources` and so on) sit at the same level.

```yaml
$schema: https://tabledoc.queria.io/schemas/table/v1.json
name: series
title: Series
description: |-
  Every series of every database on the search site. One row is one series.
primary_key: [db, series_code]
sources: [search-site]
columns:
  - name: db
    title: Database
    description: The same as db in databases
    dimension: categorical
  - name: series_code
    title: Series code
  - name: last_update
    title: Last updated
    dimension: time
    granularity: day
```

| Key | Meaning |
| --- | --- |
| `name` | The table's name. The same as the file name when written ([which table](/spec/files#which-table)) |
| `title`, `title_reading`, `description`, `topics`, `synonyms` | `topics` as a repository's topics on GitHub |
| `hidden` | `true` keeps the table out of lists and search, such as a table only other tables read. Default `false` |
| `primary_key` | The columns that identify a row. When the table lists `columns`, a key column not among them gives a warning: it is likely misspelled |
| `licenses`, `sources`, `temporal_coverage`, `spatial_coverage` | Only when they differ from the dataset's |
| `sql`, `depends_on` | For a table dbt does not build: the SQL it is made from and the tables it reads |
| `documents` | Paths of the table's documents |
| `columns` | `name`, `title`, `title_reading`, `description`, `topics`, `synonyms`, `asset`, and the semantic keys `entity`, `dimension`, `granularity` |
| `metrics` | How the table is aggregated ([semantics](/spec/semantics)) |
| `annotations` | Keys for other readers |

Types, nullability and row counts are not written. The data store holds the structure.

`asset: true` says the column's value is the path of a file that belongs to the row.

## Which table

- The name and place decide: `<schema>/<table>.tabledoc.yml` describes `<schema>.<table>`. A file directly under the root is in the `main` schema
- In a dbt project, `<model>.tabledoc.yml` next to the model's file (`<model>.sql`, or `<model>.py` for a Python model) describes that model's table, named by the model's `schema` and `alias`. A table file there with no model beside it is an error
- A table file anywhere else, or a `name` other than the file name, is an error
- dbt parses every yml under its model paths, and a table file's `sources` is not what dbt's `sources:` is. A dbt project with table files lists `*.tabledoc.yml` in `.dbtignore`; without it is an error

## Licenses, sources and contributors

Each license, source and contributor has an `id`: short, fixed, and unique in the dataset. The tables refer to them by it, so a title can be corrected without changing what refers to it.

```yaml
licenses:
  - CC-BY-4.0                       # an id alone
  - id: boj-copyright
    title: Bank of Japan copyright and disclaimer
    url: https://www.boj.or.jp/en/about/copyright.htm
sources:
  - id: search-site
    title: Bank of Japan time-series data search site
    url: https://www.stat-search.boj.or.jp/
```

- An entry is written in full once, in `tabledoc.yml` or in any table file, and by its `id` alone anywhere else (`sources: [search-site]`)
- An entry whose keys all match the entry with the same `id` (`{id, path}` beside `{id, title, path}`, say) refers to it. Two entries with the same `id` that differ in a key are an error
- A license that has an SPDX identifier takes it as its `id`. tabledoc knows the title, URL and terms of the licenses in [`licenses.json`](https://github.com/queria-io/tabledoc/blob/main/src/tabledoc/licenses.json): some SPDX licenses and terms of use that have no SPDX identifier, such as `JP-PDL-1.0`. A license with one of those `id`s is written by its `id` alone, and tabledoc fills in the rest; where other keys are written, tabledoc's win and it warns
- A license whose `id` is written alone, defined nowhere and unknown to tabledoc is that `id` alone. A source whose `id` is defined nowhere is an error
- A license is `{id, url, title, commercial_use, share_alike, attribution_required}`, a source `{id, title, url}`, and a contributor `{id, title, url, roles}`. Contributors are the dataset's only
- `roles` are roles of ISO 19115-1 (`CI_RoleCode`): `resourceProvider`, `custodian`, `owner`, `user`, `distributor`, `originator`, `pointOfContact`, `principalInvestigator`, `processor`, `publisher`, `author`, `sponsor`, `coAuthor`, `collaborator`, `editor`, `mediator`, `rightsHolder`, `contributor`, `funder` and `stakeholder`. Any other role is an error
- `distributions` are the files the dataset is published as, for people to download: `{id, title, url, format, tables}`, with `id` and `url` required. `format` is a media type (`text/csv`) or a name (`Parquet`). `tables` names the tables the file holds, as `<schema>.<table>`; a table not described here gives a warning. A reader takes a table's column names and types from the table, so a file that holds one table can be read as that table. Distributions are the dataset's only, and two with the same `id` are an error

## Coverage

`spatial_coverage` is a list of the areas the data covers. An area is one of:

- A country: its ISO 3166-1 alpha-2 code (`JP`, `US`)
- A subdivision of a country: its ISO 3166-2 code (`JP-13` for Tokyo, `US-CA` for California)
- A municipality of Japan: its 6-digit local government code (`131016` for Chiyoda, Tokyo), the `city` code system of [Identifiers](/spec/identifiers#city)
- The world or a region of it: the 3-digit code of a geographic region in [UN M49](https://unstats.un.org/unsd/methodology/m49/) (`"001"` for the world, `"150"` for Europe, `"142"` for Asia). Write it in quotes, so that YAML keeps it a string
- The European Union: `EU`

Any other form is an error, and so are the M49 codes of countries (`392`) and of groups that are not geographic regions (`199`, the least developed countries). For a group that is not a region, such as the members of an organization, list the countries. Write the smallest areas that cover the data, and the country when it covers all of it.

`temporal_coverage` is the period the data covers, `{start, end}`. Each is a year (`2020`), a month (`2020-04`) or a day (`2020-04-01`), as in ISO 8601, and a year may be written as a number. `end` is left empty while the data is still updated. Any other form is an error.

## Languages

Text people read can be written in more than one language. Write the value as a map from a BCP 47 tag to the text, or as the text alone, which is in the dataset's `language`.

```yaml
language: ja
title:
  ja: 日本銀行時系列統計
  en: Bank of Japan time-series statistics
topics:
  ja: [日本銀行, 金利]
  en: [Bank of Japan, interest rates]
columns:
  - name: db
    title: {ja: データベース, en: Database}
    description: databases の db と同じ
```

- `title`, `title_reading`, `description`, `topics` and `synonyms` of the dataset, its schemas, tables and columns take either form. A list becomes a map from a tag to a list
- Values that point at something, or come from a fixed set, hold one value: `name`, `repository`, `primary_key`, `entity`, `language`, `$schema`, `issued`, `update_frequency`, `dimension`, `granularity`, `agg`, `expr`, `sql`, `depends_on`, `id`, `roles`, `format`, `hidden`, `image`, `spatial_coverage`, `temporal_coverage`, and the paths in `documents`. Written in other languages, they would no longer point at the same table, column or file
- Every other text is written once, in `language`: `homepage`, the `title` and `url` of licenses, sources, contributors and distributions, and a metric's `description`. The names of licenses and sources are those their publishers give them. A map there is an error
- Keys under `annotations:` are the reader's own
- A tag is checked as BCP 47. A map with no text is an error
- In a dbt project's yml, `description` is the text alone, in `language`. dbt does not take a map there
- `tabledoc.read` returns these values as maps always: the text alone becomes `{<language>: text}`, and `{und: text}` without `language`
