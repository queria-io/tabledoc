---
title: Writing Markdown for AI
sidebar:
  label: Markdown for AI
description: "tabledoc export --markdown: one Markdown file for the dataset, each schema and each table."
---

`tabledoc export --markdown <folder>` checks the description as `validate` does, then writes it as Markdown: one file for the dataset, one for each schema and one for each table. AI assistants and people read the folder as it is, or it is published with the data's documentation.

```bash
tabledoc export --markdown ai-docs/
```

| File | Content |
| --- | --- |
| `README.md` | The dataset's title, description, licenses, sources and the other keys of `tabledoc.yml`; its schemas and tables, each with a link and the first paragraph of its description; its documents; then its overview (`README.md`) |
| `<schema>/README.md` | The schema's title and description, its tables and documents, then its guide |
| `<schema>/<table>/README.md` | The table's title, description, primary key, licenses, sources, `materialized`; its columns (title, description, semantics, `asset`) and metrics as tables; for each column with an `entity`, a link to its definition when it is one of the [identifiers](/spec/identifiers) (the Japanese page for a dataset in Japanese) and the other tables in the dataset with the same `entity`; the tables it reads and the tables that read it, as links when they are in the dataset; its SQL; its documents; then its guide |

- The files are at the [paths in the dataset](/spec/documents#paths-in-the-dataset), and every other file of `files` (documents, images) is written at its path too, so the links in the guides keep working
- A guide comes after a rule (`---`) as written. Its headings are not changed
- Text written in more than one language is written in the dataset's `language` (else the undetermined one, else the first by tag)
- Keys for other readers (`annotations:`) are not written
- Types, nullability and row counts are not in the description, so they are not written either
- A file already in the folder is not replaced, and nothing is written, unless `--force`. Files of an earlier export that are no longer written stay in the folder
- The folder also gets a `.tabledoc-export` file. tabledoc does not read the files under a folder that holds one, so the folder can be inside the root
- On an error (with `--strict`, a warning) nothing is written
