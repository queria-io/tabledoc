---
title: Specification (v1)
sidebar:
  label: Overview
description: "The vocabulary for describing a dataset, the files it is written in, and what the tabledoc CLI does with them."
---

tabledoc is a convention for describing a dataset to people and AI: what each table and column means, its licenses, sources and contributors, and the guides that go with it. An author writes the description in files, YAML and Markdown, kept in Git next to the code that builds the data ([Files](/spec/files)). In a dbt project, part of it comes from dbt ([dbt projects](/spec/dbt)).

tabledoc checks the files and writes the description out for its readers:

- One JSON document, with a JSON Schema, for other programs ([Reading as JSON](/spec/json))
- Markdown, one file per table, for AI assistants and people ([Writing Markdown for AI](/spec/markdown))
- A static site of the dataset: HTML for people, with Markdown and `llms.txt` for AI ([Writing a static site](/spec/site))
- The tables of the schema `_tabledoc` in a DuckLake catalog, next to the data, so that the description is versioned with it ([The tables](/spec/ducklake))

tabledoc does not connect to a database to collect what it describes, and it keeps no history: the files are kept in Git, and a DuckLake catalog versions its tables with the data (a DuckLake snapshot, an FDL version).

The `tabledoc` command is the reference implementation.

## Commands

- `tabledoc init`: write the files an author starts from, with the tables and columns of a DuckLake catalog ([Starting the files from a catalog](/spec/ducklake/init))
- `tabledoc validate`: check the author's files
- `tabledoc load`: check them and write the description into the tables of a DuckLake catalog ([Writing into a DuckLake catalog](/spec/ducklake/load))
- `tabledoc dump`: write the files of the description a catalog holds ([Writing the files from a catalog](/spec/ducklake/dump))
- `tabledoc export --json`: check them and write the description as one JSON document ([Reading as JSON](/spec/json))
- `tabledoc export --markdown`: check them and write them as Markdown, one file per table ([Writing Markdown for AI](/spec/markdown))
- `tabledoc export --site`: check them and write a static site of the dataset, for people and AI ([Writing a static site](/spec/site))

It exits with 1 when there are errors (with `--strict`, warnings too) and 2 when the files or the catalog cannot be read or written at all.

## $schema and versions

- tabledoc ships its JSON Schemas and serves them at `https://tabledoc.queria.io/schemas/<kind>/v<n>.json`. The kinds are `dataset` and `table`, which authors write, and `description`, which `tabledoc export --json` writes
- Adding keys keeps the version. Until `v1` is fixed, its keys may still be renamed or removed; tabledoc then reads only the keys of this page. Once it is fixed, changing what a key means, or removing one, makes `v2`, and tabledoc reads both for a while
- A file with a `$schema` this tabledoc does not know is refused, with a request to upgrade tabledoc
