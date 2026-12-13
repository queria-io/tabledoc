---
title: Reading from Python
sidebar:
  label: Python
description: "What tabledoc.read returns."
---

Programs that send the description somewhere, or turn it into another format, read it with `tabledoc.read`. It checks the files as `validate` does and returns the description.

```python
from pathlib import Path

import tabledoc

report = tabledoc.Report()
d = tabledoc.read(tabledoc.Options(Path("shop")), report)  # the folder of tabledoc.yml
if report.failed:
    print(report.render())
d.dataset   # {"name": "boj", "title": …, "documents": ["README.md", "methodology.md"], "image": "docs/cover.png"}
d.schemas   # [{"name": "timeseries", "title": "Time series"}]
d.tables    # [{"schema": "timeseries", "name": "series", "sql": …, "depends_on": […], "documents": ["timeseries/series/README.md"], "columns": […]}]
d.files     # [File(path="README.md", sha256="…", bytes=1234, media_type="text/markdown", local="README.md"), …]
d.source    # {"repository": "https://github.com/…", "commit": "…", "path": "", "dirty": False}
d.dependencies  # {"other": {"url": "https://…"}}: the other datasets the SQL reads, by the name it reads them under, as `dependencies` of FDL's tables.json
d.content(d.files[0])  # the bytes of that file
d.to_dict()  # the whole description as tabledoc export --json writes it
```

- `source` is the Git working copy: `repository` is the `origin` remote as an https URL (without credentials or `.git`), `commit` is HEAD, `path` goes from the repository's root to the folder of `tabledoc.yml`, and `dirty` says whether there were changes not committed. It is None outside Git, or with `Options(with_source=False)`
- Documents are referred to by their [paths in the dataset](/spec/documents#paths-in-the-dataset). `files` lists every file whose content is meant to go with the description (the documents and what they link to) with that path, its sha256, size and media type, and `local`, its path under the root. Each `documents`, `schemas[].documents` included, lists paths in `files`; the one whose name is `README.md` is the guide. `content` gives what goes into the dataset for a file: its bytes, or a Markdown document with its links rewritten
- Licenses and sources written by their `id` alone come out as the entry that defines them
- Tables are sorted by `schema`, then `name`, and keys come in a fixed order. The same files give the same records
- `to_dict()` gives the document [`tabledoc export --json`](/spec/json) writes, with its `$schema`
- The structure (types, nullability, row counts, whether a table is a view) is not in it
