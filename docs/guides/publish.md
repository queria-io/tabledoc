---
title: Publish a dataset
sidebar:
  label: Publishing
description: Describe a dataset you publish or share, and publish the description as a static site for people and AI assistants.
---

A dataset you publish or share is used by people who cannot ask you about it. They need the terms of use, where the data comes from, who made it, what one row is, which columns join with other data, and how often it changes. This guide writes those in the dataset's repository and publishes them with the data.

## Write what the receivers need

Write these keys in `tabledoc.yml` ([Files](/spec/files)):

| Key | What the receiver learns |
| --- | --- |
| `licenses` | Whether they may use, change and redistribute the data. A license with an SPDX identifier, or one in tabledoc's list such as `JP-PDL-1.0`, is written by its `id` alone |
| `sources` | Where the data comes from. A table that comes from one source refers to it by `id` |
| `contributors` | Who made, publishes and holds the rights to the data (`roles`) |
| `distributions` | Where to download the data, and in which format |
| `update_frequency`, `issued` | How often the data changes, and when it was first published |
| `temporal_coverage`, `spatial_coverage` | The period and the area the data covers |
| `homepage`, `repository` | Where to read more, and where the code that builds the data is |

For each table, write what one row is in the first paragraph of its `description`, and its `primary_key`. Give each column that holds a code shared with other data, such as a municipality code, an `entity` ([Semantics](/spec/semantics)): the receivers find the columns they can join on by it. Use a name from [Identifiers](/spec/identifiers) when one fits, so the column joins with other datasets that use the same name.

## Check the description

```bash
tabledoc validate --strict
```

`--strict` fails on warnings too. Run it in CI on every change.

## Publish the static site

```bash
tabledoc export --site site/
```

Publish the folder as it is, on GitHub Pages say, at a fixed URL, and write that URL in `homepage`. The site has:

- An HTML page for the dataset, each schema and each table, for people
- The same pages as Markdown and an `llms.txt`, for AI assistants
- The dataset as schema.org `Dataset` in `index.html`, so search engines and dataset search find it by its title, license, source and coverage ([Structured data](/spec/site#structured-data))

Write the site again whenever the description changes, in the same CI job that publishes the data.
