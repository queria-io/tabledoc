# CHANGELOG


## v0.26.1 (2026-12-26)

### Bug Fixes

- Warn of files Git ignores behind a link, and refuse settings files in any case in dump
  ([#58](https://github.com/queria-io/tabledoc/pull/58),
  [`9d387bd`](https://github.com/queria-io/tabledoc/commit/9d387bde3e0754a099e5ba1318e98e686a9ba601))


## v0.26.0 (2026-12-25)

### Features

- Accept UN M49 region codes in spatial_coverage
  ([#57](https://github.com/queria-io/tabledoc/pull/57),
  [`2d91d50`](https://github.com/queria-io/tabledoc/commit/2d91d50e668180601542c7acf1e76a38dbb56b67))

* feat: accept UN M49 region codes in spatial_coverage

* feat: accept 003 (North America) as a region


## v0.25.0 (2026-12-25)

### Features

- Add the country identifier (ISO 3166-1) ([#56](https://github.com/queria-io/tabledoc/pull/56),
  [`9286658`](https://github.com/queria-io/tabledoc/commit/9286658ae4a3d86fb78eceb1693aca9f7fda8c8f))


## v0.24.2 (2026-12-24)

### Bug Fixes

- **licenses**: Link JP-GOV-STD-2.0 to the terms themselves
  ([#55](https://github.com/queria-io/tabledoc/pull/55),
  [`61c2397`](https://github.com/queria-io/tabledoc/commit/61c2397a6040d0f469563052501ebe9f12b5f659))

* fix(licenses): link JP-GOV-STD-2.0 to a page that still exists

* fix(licenses): link JP-GOV-STD-2.0 to the terms themselves


## v0.24.1 (2026-12-24)

### Bug Fixes

- **licenses**: Link JP-GOV-STD-2.0 to a page that still exists
  ([#54](https://github.com/queria-io/tabledoc/pull/54),
  [`03c9df7`](https://github.com/queria-io/tabledoc/commit/03c9df7c8e898cda8d9416862d25ba544c81c910))


## v0.24.0 (2026-12-20)

### Features

- Support hidden schemas ([#51](https://github.com/queria-io/tabledoc/pull/51),
  [`7051018`](https://github.com/queria-io/tabledoc/commit/7051018a4ab6cb06a6e403af69e2fe1953091260))


## v0.23.0 (2026-12-15)

### Features

- Categorical を名前の列にも書けるようにし、法人の識別子を legal_entity にする
  ([#52](https://github.com/queria-io/tabledoc/pull/52),
  [`ee54322`](https://github.com/queria-io/tabledoc/commit/ee54322b12bebbc244e4b2e3a34ad16c849f1329))

* docs: categorical を会社名・地名にも書けるようにする

categorical を、行を絞り込みグループに分ける列全般に戻す（dbt の categorical と同じ）。 場所・組織の名前の列にも書ける。結合できるコードには entity を書く。

* feat!: 法人の識別子の名前を corporate_number から legal_entity にする

vocabulary の実体の名前にそろえる。ほかの識別子（prefecture・city）と同じく、識別するものの名前にする。


## v0.22.0 (2026-12-13)

### Features

- Know Australia's ASGS area codes, its postcodes and the Open G-NAF licence
  ([#45](https://github.com/queria-io/tabledoc/pull/45),
  [`3c048be`](https://github.com/queria-io/tabledoc/commit/3c048be32969eba303c2846f720d8b190c01dedf))

Adds au.state, au.sa4, au.sa3, au.sa2, au.sa1, au.mb and au.postal_code to entities.json and the
  identifiers page, and AU-OPEN-GNAF to licenses.json, for the new gnaf and abs datasets.

Co-authored-by: Claude <noreply@anthropic.com>


## v0.21.1 (2026-12-13)

### Bug Fixes

- Do not send hidden files, and warn of files Git ignores
  ([#47](https://github.com/queria-io/tabledoc/pull/47),
  [`63cfc7b`](https://github.com/queria-io/tabledoc/commit/63cfc7b97a77bcc4403c0e57eb9d8d569309bb27))

A document, the image or a linked file whose path has a part that starts with "." is now an error
  (file-hidden) and is not sent, checked on the path as written and on the file it resolves to. A
  file Git ignores and does not track gives a warning (file-ignored).

Co-authored-by: Claude <noreply@anthropic.com>

- Keep credentials out of the URLs of other datasets
  ([#48](https://github.com/queria-io/tabledoc/pull/48),
  [`3fd53b7`](https://github.com/queria-io/tabledoc/commit/3fd53b72f0940e9594700ff3dbcdbe496ebc4124))

The URL a DuckLake ATTACH in profiles.yml gives for another dataset is written into the description.
  It now keeps no user, password, query or fragment, so a token in the ATTACH path is not published
  with it.

Co-authored-by: Claude <noreply@anthropic.com>

- Send FDL_TOKEN only where FDL_TOKEN_URL allows, and only under the remote
  ([#49](https://github.com/queria-io/tabledoc/pull/49),
  [`ec87e9b`](https://github.com/queria-io/tabledoc/commit/ec87e9b1ab258e76caf066b3a83fad4afa77a5ea))

load sent FDL_TOKEN to fdl's remote whatever FDL_TOKEN_URL said, with a scope that also matched
  other URLs starting with the same text. It now follows FDL_TOKEN_URL as fdl does (the same scheme
  and host, and a path at or below its own), and the secret's scope ends with "/".

Co-authored-by: Claude <noreply@anthropic.com>

- Write only safe paths under the folder in dump
  ([#46](https://github.com/queria-io/tabledoc/pull/46),
  [`78834f9`](https://github.com/queria-io/tabledoc/commit/78834f9ca8c69a9fcd00c9983eac849394e65e6d))

* fix: write only safe paths under the folder in dump

dump now refuses, before writing anything, a path that would pass through a symbolic link in the
  folder, names a hidden file or folder, holds a backslash, a colon or a control character, or has a
  part Windows cannot write. A file of the files table cannot be one that tabledoc or dbt reads as
  settings (tabledoc.yml, *.tabledoc.yml, dbt_project.yml, profiles.yml).

Each file is fetched by a well-formed sha256 and read no further than the bytes the files table
  gives.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

* fix: say which sha256 a file of the wrong size was read for

---------

Co-authored-by: Claude <noreply@anthropic.com>


## v0.21.0 (2026-12-13)

### Documentation

- Mark the specification as a draft until tabledoc 1.0.0
  ([#43](https://github.com/queria-io/tabledoc/pull/43),
  [`034668e`](https://github.com/queria-io/tabledoc/commit/034668e5a7b8037486a90cc4f1a4e3842dc26f4b))

* feat: write the description as JSON with tabledoc export --json

tabledoc export --json <file> (- for standard output) checks the files as validate does and writes
  the description as one JSON document: what tabledoc.read returns, with text always as maps by
  language, licenses and sources as whole entries, and documents by their paths in the dataset. The
  document holds to the new JSON Schema description/v1.json, served with the others.
  Description.to_dict() gives the same document in Python.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

* docs: split the specification into the format and the tabledoc command

The pages of the format (files, documents, semantics, identifiers, dbt, the tables, JSON) and those
  of the reference implementation (commands, Python, Markdown, site, load, init, dump) are now two
  groups in the sidebar. Their URLs do not change. The overview says what conforms: files, readers
  and writers of the tables, and that options, environment variables, findings, exit codes and FDL
  are tabledoc's own. A new Commands page holds the commands, shared options, environment variables
  and exit codes, and the format pages no longer name options.

* feat!: check issued, granularity and agg against fixed values

issued has to be a date on the calendar, granularity one of dbt's time granularities and agg one of
  dbt's aggregation types; any other value is a schema error in validate, as it was only at load
  (issued) or never. YAML dates are read as the text written, so 2026-02-30 is an error, not a
  crash. A primary key column missing from the columns a table lists is a warning. The docs no
  longer say validate checks the files against the tables: load does.

* test: expect the warning for a key column not among the columns

* feat: take ISO 3166-2 subdivisions in spatial_coverage

An area can now be a subdivision of any country (JP-13, US-CA) besides a country and a Japanese
  municipality code. The format says which forms an area takes, and that the identifiers tabledoc
  knows are Japan's for now.

* feat: keep asset in the columns table and name any catalog's URL

The columns table gets an asset column, so the tables hold whether a column's values are paths of
  files, and dump writes it back. The format pages no longer lean on FDL: where files are stored and
  what was counted are the data store's to say. Another dataset is named by its catalog's URL, or by
  the dataset's when the catalog is published under it as <dataset>/versions/<version>/metadata.db;
  only the latter are declared to FDL as dependencies.

* feat: say which tables a distribution holds

A distribution takes `tables`, the tables the file holds as schema.table. They are written into the
  new table distribution_tables and dumped back. validate warns about a table not described; load
  makes it an error when the table is not in the catalog.

* feat!: fix the forms of temporal_coverage and the contributor roles

temporal_coverage start and end are a year, a month or a day as in ISO 8601, and roles come from ISO
  19115-1 CI_RoleCode. The site maps author and originator to schema.org creator.

* docs: mark the specification as a draft until tabledoc 1.0.0

---------

Co-authored-by: Claude <noreply@anthropic.com>

### Features

- Know government licences outside Japan and name other countries' code systems
  ([#44](https://github.com/queria-io/tabledoc/pull/44),
  [`ac7be56`](https://github.com/queria-io/tabledoc/commit/ac7be56c8b6c6464d15753d8e7091a58f97d2a1d))


## v0.20.0 (2026-12-13)

### Features

- Fix the forms of temporal_coverage and the contributor roles
  ([#42](https://github.com/queria-io/tabledoc/pull/42),
  [`56a3bd5`](https://github.com/queria-io/tabledoc/commit/56a3bd510a5033867852859f0cdf89b8f105e781))

* feat: write the description as JSON with tabledoc export --json

tabledoc export --json <file> (- for standard output) checks the files as validate does and writes
  the description as one JSON document: what tabledoc.read returns, with text always as maps by
  language, licenses and sources as whole entries, and documents by their paths in the dataset. The
  document holds to the new JSON Schema description/v1.json, served with the others.
  Description.to_dict() gives the same document in Python.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

* docs: split the specification into the format and the tabledoc command

The pages of the format (files, documents, semantics, identifiers, dbt, the tables, JSON) and those
  of the reference implementation (commands, Python, Markdown, site, load, init, dump) are now two
  groups in the sidebar. Their URLs do not change. The overview says what conforms: files, readers
  and writers of the tables, and that options, environment variables, findings, exit codes and FDL
  are tabledoc's own. A new Commands page holds the commands, shared options, environment variables
  and exit codes, and the format pages no longer name options.

* feat!: check issued, granularity and agg against fixed values

issued has to be a date on the calendar, granularity one of dbt's time granularities and agg one of
  dbt's aggregation types; any other value is a schema error in validate, as it was only at load
  (issued) or never. YAML dates are read as the text written, so 2026-02-30 is an error, not a
  crash. A primary key column missing from the columns a table lists is a warning. The docs no
  longer say validate checks the files against the tables: load does.

* test: expect the warning for a key column not among the columns

* feat: take ISO 3166-2 subdivisions in spatial_coverage

An area can now be a subdivision of any country (JP-13, US-CA) besides a country and a Japanese
  municipality code. The format says which forms an area takes, and that the identifiers tabledoc
  knows are Japan's for now.

* feat: keep asset in the columns table and name any catalog's URL

The columns table gets an asset column, so the tables hold whether a column's values are paths of
  files, and dump writes it back. The format pages no longer lean on FDL: where files are stored and
  what was counted are the data store's to say. Another dataset is named by its catalog's URL, or by
  the dataset's when the catalog is published under it as <dataset>/versions/<version>/metadata.db;
  only the latter are declared to FDL as dependencies.

* feat: say which tables a distribution holds

A distribution takes `tables`, the tables the file holds as schema.table. They are written into the
  new table distribution_tables and dumped back. validate warns about a table not described; load
  makes it an error when the table is not in the catalog.

* feat!: fix the forms of temporal_coverage and the contributor roles

temporal_coverage start and end are a year, a month or a day as in ISO 8601, and roles come from ISO
  19115-1 CI_RoleCode. The site maps author and originator to schema.org creator.

---------

Co-authored-by: Claude <noreply@anthropic.com>


## v0.19.0 (2026-12-13)

### Features

- Say which tables a distribution holds ([#41](https://github.com/queria-io/tabledoc/pull/41),
  [`88a4f56`](https://github.com/queria-io/tabledoc/commit/88a4f56c7ce9548b2fd62fc07ac7de3c6f86d64a))

* feat: write the description as JSON with tabledoc export --json

tabledoc export --json <file> (- for standard output) checks the files as validate does and writes
  the description as one JSON document: what tabledoc.read returns, with text always as maps by
  language, licenses and sources as whole entries, and documents by their paths in the dataset. The
  document holds to the new JSON Schema description/v1.json, served with the others.
  Description.to_dict() gives the same document in Python.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

* docs: split the specification into the format and the tabledoc command

The pages of the format (files, documents, semantics, identifiers, dbt, the tables, JSON) and those
  of the reference implementation (commands, Python, Markdown, site, load, init, dump) are now two
  groups in the sidebar. Their URLs do not change. The overview says what conforms: files, readers
  and writers of the tables, and that options, environment variables, findings, exit codes and FDL
  are tabledoc's own. A new Commands page holds the commands, shared options, environment variables
  and exit codes, and the format pages no longer name options.

* feat!: check issued, granularity and agg against fixed values

issued has to be a date on the calendar, granularity one of dbt's time granularities and agg one of
  dbt's aggregation types; any other value is a schema error in validate, as it was only at load
  (issued) or never. YAML dates are read as the text written, so 2026-02-30 is an error, not a
  crash. A primary key column missing from the columns a table lists is a warning. The docs no
  longer say validate checks the files against the tables: load does.

* test: expect the warning for a key column not among the columns

* feat: take ISO 3166-2 subdivisions in spatial_coverage

An area can now be a subdivision of any country (JP-13, US-CA) besides a country and a Japanese
  municipality code. The format says which forms an area takes, and that the identifiers tabledoc
  knows are Japan's for now.

* feat: keep asset in the columns table and name any catalog's URL

The columns table gets an asset column, so the tables hold whether a column's values are paths of
  files, and dump writes it back. The format pages no longer lean on FDL: where files are stored and
  what was counted are the data store's to say. Another dataset is named by its catalog's URL, or by
  the dataset's when the catalog is published under it as <dataset>/versions/<version>/metadata.db;
  only the latter are declared to FDL as dependencies.

* feat: say which tables a distribution holds

A distribution takes `tables`, the tables the file holds as schema.table. They are written into the
  new table distribution_tables and dumped back. validate warns about a table not described; load
  makes it an error when the table is not in the catalog.

---------

Co-authored-by: Claude <noreply@anthropic.com>


## v0.18.0 (2026-12-13)

### Features

- Keep asset in the columns table and name any catalog's URL
  ([#40](https://github.com/queria-io/tabledoc/pull/40),
  [`53ba1df`](https://github.com/queria-io/tabledoc/commit/53ba1dfbac45b7c07d443c4048ae281fe667477f))

* feat: write the description as JSON with tabledoc export --json

tabledoc export --json <file> (- for standard output) checks the files as validate does and writes
  the description as one JSON document: what tabledoc.read returns, with text always as maps by
  language, licenses and sources as whole entries, and documents by their paths in the dataset. The
  document holds to the new JSON Schema description/v1.json, served with the others.
  Description.to_dict() gives the same document in Python.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

* docs: split the specification into the format and the tabledoc command

The pages of the format (files, documents, semantics, identifiers, dbt, the tables, JSON) and those
  of the reference implementation (commands, Python, Markdown, site, load, init, dump) are now two
  groups in the sidebar. Their URLs do not change. The overview says what conforms: files, readers
  and writers of the tables, and that options, environment variables, findings, exit codes and FDL
  are tabledoc's own. A new Commands page holds the commands, shared options, environment variables
  and exit codes, and the format pages no longer name options.

* feat!: check issued, granularity and agg against fixed values

issued has to be a date on the calendar, granularity one of dbt's time granularities and agg one of
  dbt's aggregation types; any other value is a schema error in validate, as it was only at load
  (issued) or never. YAML dates are read as the text written, so 2026-02-30 is an error, not a
  crash. A primary key column missing from the columns a table lists is a warning. The docs no
  longer say validate checks the files against the tables: load does.

* test: expect the warning for a key column not among the columns

* feat: take ISO 3166-2 subdivisions in spatial_coverage

An area can now be a subdivision of any country (JP-13, US-CA) besides a country and a Japanese
  municipality code. The format says which forms an area takes, and that the identifiers tabledoc
  knows are Japan's for now.

* feat: keep asset in the columns table and name any catalog's URL

The columns table gets an asset column, so the tables hold whether a column's values are paths of
  files, and dump writes it back. The format pages no longer lean on FDL: where files are stored and
  what was counted are the data store's to say. Another dataset is named by its catalog's URL, or by
  the dataset's when the catalog is published under it as <dataset>/versions/<version>/metadata.db;
  only the latter are declared to FDL as dependencies.

---------

Co-authored-by: Claude <noreply@anthropic.com>


## v0.17.0 (2026-12-13)

### Features

- Take ISO 3166-2 subdivisions in spatial_coverage
  ([#39](https://github.com/queria-io/tabledoc/pull/39),
  [`00372e5`](https://github.com/queria-io/tabledoc/commit/00372e57db6d458b638e1017fc7e0ff4656403df))

* feat: write the description as JSON with tabledoc export --json

tabledoc export --json <file> (- for standard output) checks the files as validate does and writes
  the description as one JSON document: what tabledoc.read returns, with text always as maps by
  language, licenses and sources as whole entries, and documents by their paths in the dataset. The
  document holds to the new JSON Schema description/v1.json, served with the others.
  Description.to_dict() gives the same document in Python.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

* docs: split the specification into the format and the tabledoc command

The pages of the format (files, documents, semantics, identifiers, dbt, the tables, JSON) and those
  of the reference implementation (commands, Python, Markdown, site, load, init, dump) are now two
  groups in the sidebar. Their URLs do not change. The overview says what conforms: files, readers
  and writers of the tables, and that options, environment variables, findings, exit codes and FDL
  are tabledoc's own. A new Commands page holds the commands, shared options, environment variables
  and exit codes, and the format pages no longer name options.

* feat!: check issued, granularity and agg against fixed values

issued has to be a date on the calendar, granularity one of dbt's time granularities and agg one of
  dbt's aggregation types; any other value is a schema error in validate, as it was only at load
  (issued) or never. YAML dates are read as the text written, so 2026-02-30 is an error, not a
  crash. A primary key column missing from the columns a table lists is a warning. The docs no
  longer say validate checks the files against the tables: load does.

* test: expect the warning for a key column not among the columns

* feat: take ISO 3166-2 subdivisions in spatial_coverage

An area can now be a subdivision of any country (JP-13, US-CA) besides a country and a Japanese
  municipality code. The format says which forms an area takes, and that the identifiers tabledoc
  knows are Japan's for now.

---------

Co-authored-by: Claude <noreply@anthropic.com>


## v0.16.0 (2026-12-13)

### Documentation

- Split the specification into the format and the tabledoc command
  ([#37](https://github.com/queria-io/tabledoc/pull/37),
  [`82bc326`](https://github.com/queria-io/tabledoc/commit/82bc326f4742bd719c1af5e8dd4116e51ea1ba77))

* feat: write the description as JSON with tabledoc export --json

tabledoc export --json <file> (- for standard output) checks the files as validate does and writes
  the description as one JSON document: what tabledoc.read returns, with text always as maps by
  language, licenses and sources as whole entries, and documents by their paths in the dataset. The
  document holds to the new JSON Schema description/v1.json, served with the others.
  Description.to_dict() gives the same document in Python.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

* docs: split the specification into the format and the tabledoc command

The pages of the format (files, documents, semantics, identifiers, dbt, the tables, JSON) and those
  of the reference implementation (commands, Python, Markdown, site, load, init, dump) are now two
  groups in the sidebar. Their URLs do not change. The overview says what conforms: files, readers
  and writers of the tables, and that options, environment variables, findings, exit codes and FDL
  are tabledoc's own. A new Commands page holds the commands, shared options, environment variables
  and exit codes, and the format pages no longer name options.

---------

Co-authored-by: Claude <noreply@anthropic.com>

### Features

- Check issued, granularity and agg against fixed values
  ([#38](https://github.com/queria-io/tabledoc/pull/38),
  [`e7099ca`](https://github.com/queria-io/tabledoc/commit/e7099cab65aead3fdfb667e1c4bc38479cd19b22))

* feat: write the description as JSON with tabledoc export --json

tabledoc export --json <file> (- for standard output) checks the files as validate does and writes
  the description as one JSON document: what tabledoc.read returns, with text always as maps by
  language, licenses and sources as whole entries, and documents by their paths in the dataset. The
  document holds to the new JSON Schema description/v1.json, served with the others.
  Description.to_dict() gives the same document in Python.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

* docs: split the specification into the format and the tabledoc command

The pages of the format (files, documents, semantics, identifiers, dbt, the tables, JSON) and those
  of the reference implementation (commands, Python, Markdown, site, load, init, dump) are now two
  groups in the sidebar. Their URLs do not change. The overview says what conforms: files, readers
  and writers of the tables, and that options, environment variables, findings, exit codes and FDL
  are tabledoc's own. A new Commands page holds the commands, shared options, environment variables
  and exit codes, and the format pages no longer name options.

* feat!: check issued, granularity and agg against fixed values

issued has to be a date on the calendar, granularity one of dbt's time granularities and agg one of
  dbt's aggregation types; any other value is a schema error in validate, as it was only at load
  (issued) or never. YAML dates are read as the text written, so 2026-02-30 is an error, not a
  crash. A primary key column missing from the columns a table lists is a warning. The docs no
  longer say validate checks the files against the tables: load does.

* test: expect the warning for a key column not among the columns

---------

Co-authored-by: Claude <noreply@anthropic.com>


## v0.15.0 (2026-12-13)

### Features

- Write the description as JSON with tabledoc export --json
  ([#36](https://github.com/queria-io/tabledoc/pull/36),
  [`66e5f66`](https://github.com/queria-io/tabledoc/commit/66e5f668926dab2d912c9d94293c5fcafc7767bf))

tabledoc export --json <file> (- for standard output) checks the files as validate does and writes
  the description as one JSON document: what tabledoc.read returns, with text always as maps by
  language, licenses and sources as whole entries, and documents by their paths in the dataset. The
  document holds to the new JSON Schema description/v1.json, served with the others.
  Description.to_dict() gives the same document in Python.

Co-authored-by: Claude <noreply@anthropic.com>


## v0.14.1 (2026-12-13)

### Bug Fixes

- Omit local Git origin from dataset repository metadata
  ([#35](https://github.com/queria-io/tabledoc/pull/35),
  [`4873d9e`](https://github.com/queria-io/tabledoc/commit/4873d9e1208e82e38f1830d5a7a04885b7046e2e))


## v0.14.0 (2026-12-10)

### Features

- Drop the older format and the profile tables, one language for names
  ([#34](https://github.com/queria-io/tabledoc/pull/34),
  [`aaf276a`](https://github.com/queria-io/tabledoc/commit/aaf276ae2aef44853993f8bdf85f737fb7127c24))

* feat!: stop reading the older format (queria.yml, Markdown front matter, earlier config.meta keys)

BREAKING CHANGE: queria.yml, Markdown table files with https://queria.io/schemas/ front matter,
  config.meta docs/listed/keywords and the schemas/legacy/ JSON Schemas are no longer read or
  served.

* feat!: remove tabledoc profile and the profile tables

What was counted in the data is not the description; the data store holds it (with FDL, each
  version's profiles).

BREAKING CHANGE: tabledoc profile and the tables table_profiles, column_profiles and column_values
  are gone.

* feat!: write homepage, the names of licenses, sources, contributors and distributions, and a
  metric's description in one language

The tables hold one value for them, so a map written in the files was dropped with a warning. Only
  the titles, readings, descriptions, topics and synonyms of the dataset, its schemas, tables and
  columns take more than one language.

BREAKING CHANGE: a map from a language to text is an error for these keys, and tabledoc.read returns
  them as the text alone.

* docs: fix v1 of the format

* Revert "docs: fix v1 of the format"

This reverts commit 6432b222d05f4dbb0045c46cc307bb4dd32f3459.

### Breaking Changes

- Queria.yml, Markdown table files with https://queria.io/schemas/ front matter, config.meta
  docs/listed/keywords and the schemas/legacy/ JSON Schemas are no longer read or served.

- Tabledoc profile and the tables table_profiles, column_profiles and column_values are gone.

- A map from a language to text is an error for these keys, and tabledoc.read returns them as the
  text alone.


## v0.13.0 (2026-11-29)

### Features

- Describe published datasets: schema.org Dataset, identifiers and distributions
  ([#33](https://github.com/queria-io/tabledoc/pull/33),
  [`7122851`](https://github.com/queria-io/tabledoc/commit/7122851ba504cd500368bc51704b03ed7304d281))


## v0.12.0 (2026-11-29)

### Documentation

- Specify tabledoc export --site, a static site for people and AI
  ([#30](https://github.com/queria-io/tabledoc/pull/30),
  [`ac86c29`](https://github.com/queria-io/tabledoc/commit/ac86c29237e8a517ba55f5a21aa15d5c2873a9e6))

- Split the site into an introduction, getting started, guides and specification pages
  ([#31](https://github.com/queria-io/tabledoc/pull/31),
  [`e9c6c2e`](https://github.com/queria-io/tabledoc/commit/e9c6c2ec14dc345f8c0b259dcf2d8fc4b6fc2765))

The specification is split by topic, and the _tabledoc tables are grouped by role under DuckLake
  catalogs. The introduction states the problem tabledoc solves and what it does not do, with the
  files at its center and the DuckLake tables as one of its outputs.

### Features

- Write a static site of the dataset with tabledoc export --site
  ([#32](https://github.com/queria-io/tabledoc/pull/32),
  [`efcec82`](https://github.com/queria-io/tabledoc/commit/efcec82d5f688a88b53acf73e5420d4d28cde359))


## v0.11.0 (2026-11-29)

### Documentation

- Match the docs to tabledoc 0.10 ([#28](https://github.com/queria-io/tabledoc/pull/28),
  [`4d9075f`](https://github.com/queria-io/tabledoc/commit/4d9075f7e987e99116898b43b1d1611d0c5879e3))

* fix: stop shipping the JSON Schema of tabledoc build, which no longer exists

* docs: match the docs to tabledoc 0.10

- Call entity columns identifiers, as the vocabulary does - Drop table from the keys that hold one
  value: only the older front matter has it - Give tabledoc.Options a Path in the Python example, as
  it needs one - dump --name falls back to the catalog's file name

### Features

- Add tabledoc init, which writes the files to start from with a catalog's tables and columns
  ([#29](https://github.com/queria-io/tabledoc/pull/29),
  [`9f0a5b5`](https://github.com/queria-io/tabledoc/commit/9f0a5b56c134deb56856079f33ca5af3ee6ff255))

* feat: add tabledoc init, which writes the files to start from with a catalog's tables and columns

* fix: refuse what init would write where it is not read, and leave the older format and dbt
  packages alone

* fix: refuse a table file that would be read as another table, and warn when a file in the way is
  kept


## v0.10.0 (2026-11-26)

### Documentation

- Narrow dimension: categorical to columns that tell what was counted or which kind
  ([#26](https://github.com/queria-io/tabledoc/pull/26),
  [`5d75258`](https://github.com/queria-io/tabledoc/commit/5d75258e9ed01834a28d3d059a44b3c96a645cd7))

* docs: narrow dimension: categorical to columns that tell what was counted or which kind

* docs: leave places, organizations, years and true/false out of categorical

* docs: a column of years is dimension: time

* docs: a categorical code column has a column of its names beside it

* docs: end the sentence

* docs: describe categorical by grouping only

* docs: keep categorical to its definition

### Features

- Declare to fdl with fdl table and fdl dependency add
  ([#27](https://github.com/queria-io/tabledoc/pull/27),
  [`8e2a2c8`](https://github.com/queria-io/tabledoc/commit/8e2a2c83f6c21ea941bb94c18a5a9522ff06d860))


## v0.9.0 (2026-11-23)

### Features

- Add tabledoc profile, which counts a DuckLake catalog's data into the profile tables
  ([#24](https://github.com/queria-io/tabledoc/pull/24),
  [`02434a4`](https://github.com/queria-io/tabledoc/commit/02434a461798bf385b44a54d05e7e3596cc36883))

* feat: add tabledoc profile, which counts a DuckLake catalog's data into the profile tables

It counts every table and view by SQL, by the rules of an FDL profile (every value up to 2,000
  distinct values, else the 10 most common), skips the tables hidden in the description, and makes
  table_profiles, column_profiles and column_values hold the counts and nothing else. A catalog fdl
  clone made is refused: fdl writes the profiles itself.

* fix: profile column types as fdl names them, leave NaN bounds out and skip what cannot be read

- kind() matches whole type names, so a list or array is not counted as its element type, and
  TIMESTAMP_NS and the like are temporal - min and max are NULL for NaN and infinity, as in an FDL
  profile - a table or view that cannot be read gets no profile and a warning, and the others are
  still counted

- Fill in the licenses tabledoc knows by id ([#25](https://github.com/queria-io/tabledoc/pull/25),
  [`c98b796`](https://github.com/queria-io/tabledoc/commit/c98b79607dc46fae5367a1484b2553936abcb26b))

tabledoc now holds the title, URL and terms of common licenses (SPDX ones and terms of use without
  an SPDX identifier, such as JP-PDL-1.0) in licenses.json. A license written by one of those ids is
  filled in on read, so every catalog holds the same entry; keys written that differ are replaced
  with a warning (known-license). dump writes such a license back as its id alone.

The spec also says what homepage is: the dataset's web page other than its repository.


## v0.8.0 (2026-11-23)

### Features

- Put the primary key in _tabledoc and settle the names of v1
  ([#23](https://github.com/queria-io/tabledoc/pull/23),
  [`b77c39a`](https://github.com/queria-io/tabledoc/commit/b77c39aa8358288a76bc2ef530ab31fcb08730b1))

* feat!: put the primary key in _tabledoc and settle the names of v1

- columns.key_position holds each column's place in the primary key - listed becomes hidden (true
  hides a table); --unlisted becomes --hide-undescribed - sources and contributors take url instead
  of path - entity is the name of a code system; dimension is categorical or time - drop keywords,
  the license spdx key and the schema key of tabledoc.yml - the profile tables use FDL's names
  (rows, min, max, count) and its value rule - the dataset table holds the dataset's name, which
  dump reads back - the spec says how each table was built, and that v1 may still change

BREAKING CHANGE: tabledoc.yml and table files with listed, path, keywords, spdx, schema or an entity
  map are refused, and readers of _tabledoc see the new column names.

* fix: read older keywords as topics and refuse catalogs of earlier tabledoc in dump

* fix: read listed and keywords in dbt config.meta as hidden and topics, keep
  schemas/tabledoc/v1.json

### Breaking Changes

- Tabledoc.yml and table files with listed, path, keywords, spdx, schema or an entity map are
  refused, and readers of _tabledoc see the new column names.


## v0.7.0 (2026-11-23)

### Features

- Read fdl's remote and data path from fdl status --json
  ([#22](https://github.com/queria-io/tabledoc/pull/22),
  [`0fa2a6e`](https://github.com/queria-io/tabledoc/commit/0fa2a6e064330229841c99f2aa3b6523df4d6323))

* feat: read fdl's remote and data path from fdl status --json

tabledoc no longer reads the files fdl keeps beside its working metadata. It runs fdl status --json
  for the remote and the data path, which needs fdl-cli 0.35 or later.

* feat: say that a working metadata from fdl-cli 0.34 needs a newer fdl


## v0.6.1 (2026-11-23)

### Bug Fixes

- Read a table file beside a dbt Python model ([#21](https://github.com/queria-io/tabledoc/pull/21),
  [`2b9b7a6`](https://github.com/queria-io/tabledoc/commit/2b9b7a681cb5916f8f7d4e1fd0eab6c3a324440c))

A dbt model can be a .py file. Accept <model>.tabledoc.yml next to <model>.py as well as
  <model>.sql.


## v0.6.0 (2026-11-23)

### Bug Fixes

- Read fdl's state from <catalog>.fdl/state.json, as fdl keeps it after 0.34
  ([#19](https://github.com/queria-io/tabledoc/pull/19),
  [`9bff5a8`](https://github.com/queria-io/tabledoc/commit/9bff5a8c739639b450c8f84d8dae0528d1f17a6d))

fdl clone keeps its state in <catalog>.fdl/state.json from the release after 0.34. load, dump and
  declare read it there, and from <catalog>.fdl.json as fdl 0.34 wrote it.

### Continuous Integration

- Release on every push to main ([#20](https://github.com/queria-io/tabledoc/pull/20),
  [`7581ea2`](https://github.com/queria-io/tabledoc/commit/7581ea21819ed2564ab9a36f2f4d0f8f70805a6c))

### Features

- Write the description as 20 tables in third normal form, and drop queria:
  ([#18](https://github.com/queria-io/tabledoc/pull/18),
  [`f57a8e8`](https://github.com/queria-io/tabledoc/commit/f57a8e873e1b324c16df57d14b02c2623a444160))

* feat!: write the description as 20 tables in third normal form, and drop queria:

Licenses, sources and contributors get ids, and tables refer to them by id. title_kana is
  title_reading, cover is image, published is listed, and synonyms is a key of its own. A table of
  another dataset in depends_on is <dataset>.<schema>.<table>.

* docs!: define tabledoc as a vocabulary with two forms, files and the _tabledoc tables

* fix: read the older format without breaking existing datasets, and keep tables load did not write

- Read cover as image only when it is a file's path - An entry whose keys all match the entry with
  the same id refers to it - Report a duplicate or unknown id in the file it is written in - Skip a
  source without an id after its schema error, instead of failing - Drop only the texts table an
  earlier tabledoc wrote - dump: refuse a catalog an earlier tabledoc wrote, and sort topics,
  synonyms and depends_on


## v0.5.0 (2026-11-22)

### Features

- Describe each table in <table>.tabledoc.yml beside its SQL, list documents in documents, and layer
  dbt's keys per key ([#17](https://github.com/queria-io/tabledoc/pull/17),
  [`10ff9d3`](https://github.com/queria-io/tabledoc/commit/10ff9d3617a6dbc34c86879d7a873bfcd3e1fdb7))

- Serve the docs and the JSON Schemas from tabledoc.queria.io on Cloudflare Workers
  ([#16](https://github.com/queria-io/tabledoc/pull/16),
  [`17c4436`](https://github.com/queria-io/tabledoc/commit/17c443604c2120440e407cf21f6fc5eeb0dedd34))

* feat!: serve the docs and the JSON Schemas from tabledoc.queria.io on Cloudflare Workers

The site is an assets-only Worker, like docs.queria.io. npm run build copies the JSON Schemas into
  dist/schemas/, served with CORS. Their URLs move from queria-io.github.io/tabledoc/schemas/ to
  tabledoc.queria.io/schemas/; the old ones were never served. GitHub Pages and its workflow are
  removed.

BREAKING CHANGE: $schema is https://tabledoc.queria.io/schemas/<kind>/v1.json

* chore: sync uv.lock with the released version

* fix: refuse the old schema URL, keep Blume's headers, build strictly, and name the custom domain
  in wrangler.jsonc

A file whose $schema is the old queria-io.github.io URL is refused with the new one, instead of
  being skipped. The schema headers are appended to the _headers Blume writes. The account comes
  from the environment, not the file.


## v0.4.0 (2026-11-22)

### Features

- Return the other datasets the SQL reads as dependencies, in the shape of FDL's tables.json
  ([#12](https://github.com/queria-io/tabledoc/pull/12),
  [`980df25`](https://github.com/queria-io/tabledoc/commit/980df258de9e8e1a1b044ba49d8813fe9561900e))


## v0.3.1 (2026-11-22)

### Bug Fixes

- Export --markdown writes text in the dataset's language
  ([#13](https://github.com/queria-io/tabledoc/pull/13),
  [`0cbda91`](https://github.com/queria-io/tabledoc/commit/0cbda917557e30989c548eadbded8ba7a97fa223))

- Keep an export inside the root out of the next read, and refuse what export cannot write
  ([#15](https://github.com/queria-io/tabledoc/pull/15),
  [`a5034bf`](https://github.com/queria-io/tabledoc/commit/a5034bf21760a603ffaab8f25d5c1dc19d90c8b8))

- Keep recognizing earlier description schemas, refuse empty text, compare tags without case
  ([#14](https://github.com/queria-io/tabledoc/pull/14),
  [`627e072`](https://github.com/queria-io/tabledoc/commit/627e0721debebf91c3f7553ebf96f704b46d23a9))


## v0.3.0 (2026-11-22)

### Features

- Mark the tables Queria does not list with "profile": false in dataset.json
  ([#6](https://github.com/queria-io/tabledoc/pull/6),
  [`fae794f`](https://github.com/queria-io/tabledoc/commit/fae794f21bf1288164f6a812e9b56e86c05fa7ff))

- Tabledoc export --markdown writes one Markdown file per table for AI to read
  ([#10](https://github.com/queria-io/tabledoc/pull/10),
  [`b2d8fca`](https://github.com/queria-io/tabledoc/commit/b2d8fca31619936304d8e108266c94e28687ec33))

- Write names, descriptions and topics in more than one language
  ([#9](https://github.com/queria-io/tabledoc/pull/9),
  [`727289b`](https://github.com/queria-io/tabledoc/commit/727289bc3dda8ebc820d141514b71798d26d20e3))

- Write the description into ordinary tables of a schema, and add tabledoc dump
  ([#7](https://github.com/queria-io/tabledoc/pull/7),
  [`4d88f7d`](https://github.com/queria-io/tabledoc/commit/4d88f7d1418802d0bc943e438a866808e81492ff))


## v0.2.0 (2026-11-21)

### Documentation

- Add the documentation site built with Blume ([#2](https://github.com/queria-io/tabledoc/pull/2),
  [`6ae0f45`](https://github.com/queria-io/tabledoc/commit/6ae0f45226b14c62197e24fed1345c0a3f23f95e))

Serve docs/ (English) and docs/ja/ (Japanese) at tabledoc.queria.io with the JSON Schemas under
  schemas/, from one Pages deployment.

### Features

- Tabledoc load writes the description into a DuckLake catalog's _meta schema
  ([#5](https://github.com/queria-io/tabledoc/pull/5),
  [`1957812`](https://github.com/queria-io/tabledoc/commit/1957812e63e9261f853ec30c652aacb75711c394))


## v0.1.0 (2026-11-17)


## v0.0.0 (2026-11-17)

### Chores

- Add the license
  ([`705af18`](https://github.com/queria-io/tabledoc/commit/705af18f4889d5fa4bc5c2bfe724c6226c20bad3))
