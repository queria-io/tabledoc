---
title: Commands
sidebar:
  label: Commands
description: "The commands of tabledoc, the reference implementation: what each does, the options they share, the environment variables they read and how they exit."
---

The `tabledoc` command is the reference implementation of [the format](/spec#what-it-covers). What this page and the pages after it say (options, environment variables, findings, exit codes, FDL) is how tabledoc works, not part of the format.

- `tabledoc init`: write the files an author starts from, with the tables and columns of a DuckLake catalog ([Starting the files from a catalog](/spec/ducklake/init))
- `tabledoc validate`: check the author's files. It reads no catalog, so it checks the files against the format and against dbt's build, not against the tables; `tabledoc load` checks that every table and column described is in the catalog
- `tabledoc load`: check them and write the description into the tables of a DuckLake catalog ([Writing into a DuckLake catalog](/spec/ducklake/load))
- `tabledoc dump`: write the files of the description a catalog holds ([Writing the files from a catalog](/spec/ducklake/dump))
- `tabledoc export --json`: check them and write the description as one JSON document ([Reading as JSON](/spec/json))
- `tabledoc export --markdown`: check them and write them as Markdown, one file per table ([Writing Markdown for AI](/spec/markdown))
- `tabledoc export --site`: check them and write a static site of the dataset, for people and AI ([Writing a static site](/spec/site))

## Options

`validate`, `load` and `export` read the files the same way and share these options:

- `--root`: the folder of `tabledoc.yml` (default: here)
- `--manifest`: dbt's `manifest.json` (default: `target/manifest.json` under the root)
- `--profiles`: dbt's `profiles.yml`, for the other datasets the SQL reads (default: `DBT_PROFILES_DIR`, else the root)
- `--strict`: fail on warnings too
- `--quiet`: hide info findings

`export` and `dump` write files: a file already there is not replaced, and nothing is written, unless `--force`.

## Environment variables

| Variable | Read by | Meaning |
| --- | --- | --- |
| `FDL_WORKING` | `init`, `load`, `dump` | The catalog when `--ducklake` is not given: fdl's working metadata |
| `FDL_DATA_PATH` | `load` | Where new data files go when `--data-path` is not given |
| `FDL_TOKEN` | `load` | Sent to fdl's `remote` and the URLs under it, to read a private dataset's data files |
| `FDL_TOKEN_URL` | `load` | When set, `FDL_TOKEN` is sent only to a `remote` under this URL (the same scheme and host, and a path at or below its own), as fdl does |
| `DBT_PROFILES_DIR` | `validate`, `load`, `export` | The folder of dbt's `profiles.yml` when `--profiles` is not given |

## Findings and exit codes

What tabledoc finds goes to standard error, one line each, as `<level>: <file>: <message> [<code>]`. An `error` breaks a rule of the format; a `warning` is advice, and `info` is worth knowing. The codes and messages may change from one version of tabledoc to the next.

It exits with 1 when there are errors (with `--strict`, warnings too) and 2 when the files or the catalog cannot be read or written at all.
