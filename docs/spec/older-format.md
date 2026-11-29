---
title: The older format
sidebar:
  label: Older format
description: "The format tabledoc replaces, which it still reads."
---

So that every dataset need not be rewritten at once, tabledoc also reads the format it replaces. Only tabledoc's format is written anew.

- Without `tabledoc.yml`, `queria.yml` (`https://queria.io/schemas/dataset/v1.json`) is read as `tabledoc.yml`. `title_kana` is read as `title_reading`, `keywords` as `topics`, `cover` as `image` when it is a file's path (one with an extension; an emoji is not read), and `synonyms` under `ai_context` as `synonyms`; `themes` and the rest of `ai_context` are not read. `catalogs` is used for `depends_on` and returned as `dependencies`
- A source's or contributor's `path`, in either older file, is read as its `url`. One without an `id` gets its `path` (else its `title`) as its `id`
- Markdown whose front matter has `$schema: https://queria.io/schemas/table/v1.json` is read as a table file (the front matter) and its guide (the text below). `table:` says which table, `fields` is `columns`, `keywords` is `topics`, `published: false` is `hidden: true` (and `published: true` is `hidden: false`), and `ai_context` and `themes` are read as in `queria.yml`. The guide is that Markdown's path, and what is sent is the text without the front matter
- A field's `semantic: {role, name, agg}` is read as: `role: entity` → `entity: <name>`; `role: dimension` → `dimension: categorical`; `role: measure` → a metric `{name: <column>, agg, expr: <column>}` on the table (without `agg`, a warning)
- `docs` (and `schemas[].docs`) is read as `documents`, and a schema's `guide` as one of its `documents`
- In dbt's `config.meta`, `docs` is read as `documents`, `listed: false` as `hidden: true`, and `keywords` as `topics`
- `tabledoc.yml` and `queria.yml` in the same folder is an error
