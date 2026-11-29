---
title: Give the description to AI
sidebar:
  label: AI assistants
description: Write the description as Markdown, one file per table, and hand it to an AI assistant.
---

An AI assistant that writes SQL needs to know what each table means, which columns join, and what to watch out for. `tabledoc export --markdown` writes that as Markdown, one file per table.

```bash
tabledoc export --markdown ai-docs/
```

- `ai-docs/README.md` lists the dataset's schemas and tables, with a link and the first paragraph of each description
- Each table's `README.md` has its columns, identifiers and metrics as tables, the tables it reads and the tables that read it, its SQL, and its guide
- The documents and images the guides link to are written beside them, so the links keep working

Put the folder where the assistant reads files: in the repository of the code that queries the data, for a coding assistant, or in the instructions of a chat assistant. The folder holds a `.tabledoc-export` file, so tabledoc does not read it as a description when it is inside the dataset's folder.

What each file holds is defined in [Writing Markdown for AI](/spec/markdown).
