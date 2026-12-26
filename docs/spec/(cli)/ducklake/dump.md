---
title: Writing the files from a catalog
sidebar:
  label: dump
description: "tabledoc dump: write the files of the description a DuckLake catalog holds."
---

`tabledoc dump` writes the files of the description a catalog holds: `tabledoc.yml`, a table file for each table described, and every file of the `files` table at its path. `tabledoc load` reads them back to the same tables.

```bash
tabledoc dump --ducklake work.sqlite --out description/
```

- `--ducklake`: the catalog (default: `FDL_WORKING`). `--schema`: the schema the description is in (default: `_tabledoc`). `--out`: the folder (default: here), outside `.fdl/`
- `--files`: where the files of the `files` table are, as `<files>/<sha256>`: a folder or an http(s) URL. Default: `assets/` of the `remote` that `fdl status --json` gives for fdl's working metadata. Each file is checked against its sha256 and its `bytes`, and no more than its `bytes` is read
- `--name`: the dataset's `name` in `tabledoc.yml`. Default: the `name` the `dataset` table holds, else the last part of the repository's URL, else the catalog's file name without its extension
- A file already in the folder is not replaced, and nothing is written, unless `--force`
- Nothing is written when a path in the catalog would leave the folder or pass through a symbolic link in it, names a hidden file or folder (a part that starts with `.`, such as `.git/` or `.env`), holds `\`, `:` or a control character, or has a part Windows cannot write (`con`, `nul.md`, a name that ends with a space or `.`). Nor when a file of the `files` table is one tabledoc or dbt reads as settings: `tabledoc.yml`, `*.tabledoc.yml`, `dbt_project.yml` or `profiles.yml`, in upper or lower case. Each is an error
- Each table file is at `<schema>/<table>.tabledoc.yml`. Every file stays at its path in the dataset, and the Markdown files of a folder (its `README.md` first) are listed in the `documents` of what the folder describes; the root's `README.md` is the dataset's without being listed
- Text is written as the text alone when there is one language and it is the dataset's `language`, and as a map otherwise
- A license or source is written in full where it is first used (the dataset first, then the tables by name) and by its `id` alone after that; a license that has only its `id` is written as the `id`
- What the tables do not hold is not written: `annotations`, and the other datasets the SQL reads, which come from dbt's `profiles.yml`. A table that only `--hide-undescribed` wrote gets no table file. `sql` and `depends_on` are written only for a table without `source_path` (one dbt does not build)
