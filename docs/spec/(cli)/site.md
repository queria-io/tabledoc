---
title: Writing a static site
sidebar:
  label: Static site
description: "tabledoc export --site: a static site of the dataset, with HTML for people and Markdown and llms.txt for AI."
---

`tabledoc export --site <folder>` checks the description as `validate` does, then writes a static site of the dataset: one HTML page for each page of the [Markdown](/spec/markdown), with the Markdown next to it, an `llms.txt`, and a search index. People read the HTML, AI assistants read the Markdown, and both find the pages from `index.html` or `llms.txt`. The folder is published as it is (GitHub Pages, say).

```bash
tabledoc export --site site/
```

The site is made from the files alone. It connects to no database and runs no SQL on the data, and a page does not change until the site is written again. Types, nullability and row counts are not in the description, so they are not on the pages either.

| File | Content |
| --- | --- |
| Every file of `export --markdown` | The same files at the same paths: `README.md`, `<schema>/README.md`, `<schema>/<table>/README.md`, and the other files of `files` |
| `index.html` | The dataset's page: the content of `README.md`, and the dataset as structured data ([Structured data](#structured-data)) |
| `<schema>/index.html` | A schema's page: the content of `<schema>/README.md` |
| `<schema>/<table>/index.html` | A table's page: the content of `<schema>/<table>/README.md` |
| `<path>.html` | A page for each other Markdown document (`methodology.html` for `methodology.md`) |
| `llms.txt` | The site's index for AI assistants ([llms.txt](#llmstxt)) |
| `search.json` | The search index ([Search](#search)) |

## Pages

- An HTML page shows the same content as the Markdown next to it, in the same order. The Markdown is the page for AI assistants, the HTML the page for people
- Each page has the dataset's title, which links to `index.html`, the search box, the path from the dataset to the page (dataset, schema, table), and a link to its Markdown. Its `<head>` has the title, the first paragraph of the description as `<meta name="description">`, and `<link rel="alternate" type="text/markdown">` to its Markdown
- A table's page starts with what a reader needs first: the title, the description (what one row is), the licenses, the sources and the update frequency. The columns come next; the metrics, the tables it reads and that read it, and the SQL come after them. The SQL is folded
- Each column of the columns table has the anchor `column-<name>`
- A column with an `entity` also lists the other tables in the dataset that have a column with the same `entity`, as links: the tables it joins with. The Markdown lists them too
- Guides and documents are Markdown (CommonMark and its tables). HTML written in them is shown as text. A link to a Markdown document that has a page points at its page (`README.md` at `index.html`); other links are left as they are
- Text is in the dataset's `language`, as in the Markdown, and the page's `lang` is that language. The labels (Columns, Primary key, ...) are English
- Each page holds its own style and script, so it needs no other file but `search.json`

## llms.txt

Hidden schemas and their tables are omitted from the dataset index and the table list in `llms.txt`. Their individual pages remain available by URL.

The site's index in the form of [llms.txt](https://llmstxt.org/): the dataset's title as `#`, the first paragraph of its description as a quote, its licenses and sources, then a `## Tables` list with a link to each table's Markdown and the first paragraph of its description, and a `## Documents` list of its documents. Links are relative to the site.

## Structured data

`index.html` holds the dataset as a schema.org [`Dataset`](https://schema.org/Dataset) in JSON-LD (`<script type="application/ld+json">`), so that search engines that read it, such as Google Dataset Search, can list the dataset. Text is in the dataset's `language`, and a key with no value is left out.

| schema.org | From |
| --- | --- |
| `name` | `title`, or `name` without one |
| `alternateName` | `synonyms` |
| `description` | `description` |
| `keywords` | `topics` |
| `inLanguage` | `language` |
| `url` | `homepage` |
| `license` | each license as a `CreativeWork`: its `title` (its `id` without one) and `url` |
| `isBasedOn` | each source as a `CreativeWork`, in the same way |
| `distribution` | each distribution as a `DataDownload`: `title` as `name`, `url` as `contentUrl`, `format` as `encodingFormat` |
| `creator`, `publisher`, `contributor` | each contributor as an `Organization` with its `title` and `url`: under `creator` when its first such role is `author` or `originator`, under `publisher` when it is `publisher`, under `contributor` otherwise |
| `datePublished` | `issued` |
| `temporalCoverage` | `temporal_coverage` as `<start>/<end>`, with `..` for an open end |
| `spatialCoverage` | `spatial_coverage` |

## Search

`search.json` lists what the search box finds, made when the site is written. Each entry is `{kind, name, title, text, path}`:

- `kind` is `dataset`, `schema`, `table`, `column` or `document`
- `name` is the name (`<schema>.<table>`, `<schema>.<table>.<column>`, or a document's path in the dataset), `title` the title, and `text` the first paragraph of the description, the topics, the synonyms and the `entity`
- `path` is the page, relative to the site: `<schema>/<table>/index.html#column-<name>` for a column
- Hidden schemas, hidden tables, and their columns are omitted

The search box finds the entries whose `name`, `title` or `text` holds each word typed, regardless of case. It reads `search.json` from the site, so it works when the site is served over HTTP, not when the page is opened from a disk.

## Writing

- The rules of `export --markdown` hold: a file already in the folder is not replaced unless `--force`, the folder gets a `.tabledoc-export` file, and on an error (with `--strict`, a warning) nothing is written
- A file of the dataset at a path the site writes (`index.html`, `llms.txt`, `search.json`, or a document's `.html`) is an error
- Two Markdown files with the same page (`README.md` and `index.md` in one folder) are an error
