---
title: Reading as JSON
sidebar:
  label: JSON
description: "What tabledoc export --json writes: the description as one JSON document, and its JSON Schema."
---

Programs that are not in Python, or that should not depend on tabledoc, read the description as one JSON document. `tabledoc export --json <file>` checks the files as `validate` does and writes it; `-` writes it to standard output. Nothing is written when there are errors (with `--strict`, warnings too).

```sh
tabledoc export --json description.json
tabledoc export --json - | jq '.tables[].name'
```

The document holds to the JSON Schema [`https://tabledoc.queria.io/schemas/description/v1.json`](https://tabledoc.queria.io/schemas/description/v1.json), named by its `$schema`. It is what [`tabledoc.read`](/spec/python) returns, in the form a reader takes without knowing how an author may write it:

```json
{
  "$schema": "https://tabledoc.queria.io/schemas/description/v1.json",
  "dataset": {"name": "boj", "title": {"en": "Bank of Japan time-series statistics"}, "language": "en", "licenses": [{"id": "boj-copyright", "title": "…", "url": "…"}], "documents": ["README.md", "methodology.md"]},
  "schemas": [{"name": "timeseries", "title": {"en": "Time series"}}],
  "tables": [{"schema": "timeseries", "name": "series", "primary_key": ["db", "series_code"], "sources": [{"id": "search-site", "title": "…", "url": "…"}], "documents": ["timeseries/series/README.md"], "columns": [{"name": "db", "title": {"en": "Database"}, "dimension": "categorical"}]}],
  "files": [{"path": "README.md", "sha256": "…", "bytes": 1234, "media_type": "text/markdown"}],
  "source": {"repository": "https://github.com/…", "commit": "…", "path": "", "dirty": false}
}
```

- Text people read (`title`, `title_reading`, `description`, `topics`, `synonyms` of the dataset, its schemas, tables and columns) is always a map from a BCP 47 tag to the text: the text written alone is under the dataset's `language`, and under `und` when it has none ([languages](/spec/files#languages))
- Licenses and sources are always whole entries: an `id` written alone comes out as the entry that defines it, or as tabledoc's entry for a license it knows ([licenses, sources and contributors](/spec/files#licenses-sources-and-contributors))
- `documents` and `image` are paths in `files`, the paths in the dataset ([documents](/spec/documents#paths-in-the-dataset)). The document whose name is `README.md` is the guide. The content of a file is not in the document; `sha256` says which content it is
- A table built by dbt has `materialized` and `source_path` too, and `sql` and `depends_on` as dbt built them ([dbt projects](/spec/dbt))
- `source` says which Git commit the files were read from, and is left out outside Git or with `--no-source`. `dependencies` names the other datasets the SQL reads, and is left out when there are none
- Keys with no value are left out. Tables are sorted by `schema`, then `name`, and keys come in a fixed order: the same files give the same bytes
- The structure (types, nullability, row counts, whether a table is a view) is not in it. The data store holds it
