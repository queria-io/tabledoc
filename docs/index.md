---
title: tabledoc
sidebar:
  label: Introduction
  order: 1
description: A format for describing a dataset's tables in YAML and Markdown, kept in Git with the code, and a tool that checks it and writes it out for people and AI.
---

tabledoc is a format for describing a dataset's tables, and a command that checks the description and writes it out for the people and AI that read the data. The author writes the description in YAML and Markdown files, keeps them in Git next to the code that builds the data, and reviews changes to them like changes to the code.

## The problem it solves

A table's columns, types and row counts can be read from the database. What the table means cannot: what one row is, what each code stands for, which columns join with other data, under which license it can be used, where it came from, and what to watch out for. That knowledge is written in a wiki, a spreadsheet or a catalog's web page, apart from the code that builds the table, and it drifts from the data as the code changes.

tabledoc keeps the description next to the code, in a fixed vocabulary, and checks it against the build:

- One table is described in one YAML file, next to its SQL, with a Markdown guide beside it
- The vocabulary covers what people and AI need to use a table correctly: titles and descriptions, licenses, sources and contributors, identifiers that join with other datasets, dimensions and metrics
- `tabledoc validate` checks the files in CI, so a description that does not match the tables fails like a test
- In a dbt project, descriptions, SQL and lineage come from dbt, and the keys dbt has no place for are added in the table files

## How it works

```
  YAML and Markdown in Git ─┐
  dbt's manifest (optional) ─┴─▶ tabledoc validate ─▶ Markdown for AI and people
                                                    └▶ the _tabledoc tables of a DuckLake catalog
```

- Markdown: `tabledoc export --markdown` writes one file for the dataset and one for each table, to hand to an AI assistant or publish with the data
- Static site: `tabledoc export --site` writes an HTML page next to each of those files, with `llms.txt` and a search index, to publish as it is
- DuckLake: `tabledoc load` writes the description into the tables of the schema `_tabledoc`, next to the data, so it is versioned with the data (by [FDL](https://fdl.queria.io), say). `tabledoc dump` writes the files back from them

## What it does not do

- It does not connect to a database to collect tables or keep a live copy of their state. It describes what the author writes, at the version the author writes it for
- It does not search across datasets, manage access or track usage. Those belong to the catalog or service that reads the description
- It keeps no history. Git keeps the files, and a DuckLake catalog keeps its versions

## Install

```bash
uv tool install tabledoc   # or: pip install tabledoc
```

[Getting started](/getting-started) describes a first table. The [specification](/spec) defines the files, the checks and what each command writes. The JSON Schemas are served at `https://tabledoc.queria.io/schemas/`.
