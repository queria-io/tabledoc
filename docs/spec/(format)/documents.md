---
title: Guides and documents
sidebar:
  label: Guides and documents
description: "How guides and other documents are listed, and where their files are placed in the dataset."
---

- Documents are listed by path in `documents`: the dataset's in `tabledoc.yml`, a schema's in `schemas[].documents`, a table's in its table file. Paths are relative to the root, and the file can be anywhere under it
- A document named `README.md` describes the thing it is listed under; it is the thing's guide. The others keep their names
- Two documents are listed without being written: `README.md` at the root is the dataset's, and the `.md` with the same name next to a table file (`series.md` for `series.tabledoc.yml`, or for `series.sql` in a dbt project) is that table's guide
- Two guides for one thing is an error (a table's `series.md` and a `README.md` in its `documents`, say)
- A `README.md` in a schema's folder or in `<schema>/<table>/` that no `documents` lists is not read, with a warning
- Documents have no front matter
- The files a Markdown document links to with a relative path (images, PDFs, other documents) are sent too. A link that leaves the root is an error; a link to a missing file is a warning; a link to a folder is left alone
- A hidden file (a part of its path starts with `.`, such as `.env` or `.git/config`) is not sent: listed as a document, set as the `image`, or linked to, it is an error. A file Git ignores and does not track gives a warning, since it may hold what is not meant to be published
- Build and maintenance notes belong in `CONTRIBUTING.md`, not in `documents`

## Paths in the dataset

In the dataset, each folder is one thing described: the root is the dataset, `<schema>/` a schema, `<schema>/<table>/` a table. The folder's `README.md` describes it, and its other files are its documents. tabledoc places the files there, wherever the author keeps them:

| Written | Path in the dataset |
| --- | --- |
| an entry of the dataset's `documents` | `<file name>` |
| an entry of `schemas[].documents` | `<schema>/<file name>` |
| an entry of a table's `documents` | `<schema>/<table>/<file name>` |
| a table's guide (next to its table file or model) | `<schema>/<table>/README.md` |
| a file a document links to | its path under the root |

- In a Markdown document, each relative link to a file that was placed elsewhere is rewritten to point at its new path. The `sha256` and `bytes` are those of the rewritten document
- Two files at the same path in the dataset is an error, and so is one file named for two paths in the dataset (the same document in two tables' `documents`, say)
