---
title: Specification (v1, draft)
sidebar:
  label: Overview
description: "The vocabulary for describing a dataset, the files it is written in, and what the tabledoc CLI does with them."
---

This is a draft. `v1` is not fixed yet, so its keys and the values they take may still change from one release of tabledoc to the next; [the changelog](https://github.com/queria-io/tabledoc/blob/main/CHANGELOG.md) says what changed. `v1` is fixed with tabledoc 1.0.0. Until then, pin the version of tabledoc a project uses.

tabledoc is a convention for describing a dataset to people and AI: what each table and column means, its licenses, sources and contributors, and the guides that go with it. An author writes the description in files, YAML and Markdown, kept in Git next to the code that builds the data ([Files](/spec/files)). In a dbt project, part of it comes from dbt ([dbt projects](/spec/dbt)).

tabledoc checks the files and writes the description out for its readers:

- One JSON document, with a JSON Schema, for other programs ([Reading as JSON](/spec/json))
- Markdown, one file per table, for AI assistants and people ([Writing Markdown for AI](/spec/markdown))
- A static site of the dataset: HTML for people, with Markdown and `llms.txt` for AI ([Writing a static site](/spec/site))
- The tables of the schema `_tabledoc` in a DuckLake catalog, next to the data, so that the description is versioned with it ([The tables](/spec/ducklake))

tabledoc does not connect to a database to collect what it describes, and it keeps no history: the files are kept in Git, and a DuckLake catalog versions its tables with the data (a DuckLake snapshot, an FDL version).

The `tabledoc` command is the reference implementation.

## What it covers

The specification has two parts.

- **The format**: what an author writes and what it means ([Files](/spec/files), [Guides and documents](/spec/documents), [Semantics](/spec/semantics), [Identifiers](/spec/identifiers), and what is read from [dbt projects](/spec/dbt)), and the two forms the description takes for other programs: [the tables](/spec/ducklake) of a DuckLake catalog and [JSON](/spec/json)
- **The `tabledoc` command**: the reference implementation ([Commands](/spec/cli), [Python](/spec/python), [Markdown](/spec/markdown), [static site](/spec/site), and [load](/spec/ducklake/load), [init](/spec/ducklake/init) and [dump](/spec/ducklake/dump) for DuckLake catalogs)

## Conformance

- **Files** conform when `tabledoc.yml` and each table file hold to their JSON Schema and break no rule of the format's pages that says something "is an error". What those pages say gives a warning is advice: the files still conform. `tabledoc validate` checks both and exits with 0 when the files conform
- **A reader** of the files conforms when, for files that conform, it reads the same description as tabledoc: the one [`tabledoc export --json`](/spec/json) writes, which holds to `description/v1.json`. A program can read that JSON, or the tables, instead of the files
- **A writer of the tables** conforms when the tables of `_tabledoc` it writes are as [the tables](/spec/ducklake) says, so that a reader of them reads the same description
- Nothing else is part of the format: the commands, their options and environment variables, the codes and wording of findings, exit codes, the Markdown and the site tabledoc writes, and what it does with FDL. Another implementation may do these its own way

## $schema and versions

- tabledoc ships its JSON Schemas and serves them at `https://tabledoc.queria.io/schemas/<kind>/v<n>.json`. The kinds are `dataset` and `table`, which authors write, and `description`, which `tabledoc export --json` writes
- Adding keys keeps the version. Until `v1` is fixed with tabledoc 1.0.0, its keys may still be renamed or removed, and the values they take narrowed; tabledoc then reads only the keys of this page. Once it is fixed, changing what a key means, or removing one, makes `v2`, and tabledoc reads both for a while
- A file with a `$schema` this tabledoc does not know is refused, with a request to upgrade tabledoc
