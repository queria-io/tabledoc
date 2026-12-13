---
title: tabledoc
sidebar:
  label: Introduction
  order: 1
description: A format for describing data you publish or share, in YAML and Markdown kept in Git with the code, and a tool that checks it and writes it out for the people and AI that receive the data.
---

tabledoc is a format for describing the tables of a dataset that is published or shared, and a command that checks the description and writes it out for the people and AI that receive the data. The publisher writes the description in YAML and Markdown files, keeps them in Git next to the code that builds the data, and reviews changes to them like changes to the code.

## The problem it solves

Data handed to someone else arrives without what its publisher knows. A table's columns, types and row counts can be read from the data. What the table means cannot: what one row is, what each code stands for, which columns join with other data, under which license it can be used, where it came from, and what to watch out for. Publishers write that in a PDF, a spreadsheet or a portal's web page, apart from the code that builds the data. It drifts from the data as the code changes, and an AI assistant given the data cannot read it.

tabledoc keeps the description next to the code, in a fixed vocabulary, checks it against the build, and publishes it with the data:

- One table is described in one YAML file, next to its SQL, with a Markdown guide beside it
- The vocabulary covers what a reader needs to use the data correctly: titles and descriptions, licenses, sources and contributors, the period and area the data covers, how often it is updated, identifiers that join with other datasets, dimensions and metrics
- `tabledoc validate` checks the files in CI, so a description that breaks the format fails like a test, and `tabledoc load` fails when it describes a table or column the catalog does not have
- `tabledoc export --site` writes a static site of the description: pages and search for people, Markdown and `llms.txt` for AI, and the dataset as schema.org structured data for search engines
- In a dbt project, descriptions, SQL and lineage come from dbt, and the keys dbt has no place for are added in the table files

## How it works

```
  YAML and Markdown in Git ─┐
  dbt's manifest (optional) ─┴─▶ tabledoc validate ─▶ Markdown for AI and people
                                                    └▶ the _tabledoc tables of a DuckLake catalog
```

- JSON: `tabledoc export --json` writes the description as one JSON document with a JSON Schema, for other programs to read
- Markdown: `tabledoc export --markdown` writes one file for the dataset and one for each table, to hand to an AI assistant or publish with the data
- Static site: `tabledoc export --site` writes an HTML page next to each of those files, with `llms.txt` and a search index, to publish as it is
- DuckLake: `tabledoc load` writes the description into the tables of the schema `_tabledoc`, next to the data, so it is versioned with the data (by [FDL](https://fdl.queria.io), say). `tabledoc dump` writes the files back from them

## What it does not do

- It does not connect to a database to collect tables or keep a live copy of their state. It describes what the author writes, at the version the author writes it for
- It does not search across datasets, manage access or track usage. Those belong to the catalog or service that reads the description
- It does not host the data. The publisher puts the data where readers can get it, and the description says where it came from and under which license
- It keeps no history. Git keeps the files, and a DuckLake catalog keeps its versions

## Install

```bash
uv tool install tabledoc   # or: pip install tabledoc
```

[Getting started](/getting-started) describes a first table. The [specification](/spec) defines the files, the checks and what each command writes. The JSON Schemas are served at `https://tabledoc.queria.io/schemas/`.
