---
title: JSON で読む
sidebar:
  label: JSON
description: "tabledoc export --json が書く、説明 1 つ分の JSON とその JSON Schema を定めます。"
---

Python 以外のプログラムや、tabledoc に依存したくないプログラムは、説明を 1 つの JSON として読みます。`tabledoc export --json <ファイル>` は `validate` と同じ検査をしてから JSON を書きます。`-` を渡すと標準出力に書きます。エラーがあるとき (`--strict` では警告も) は何も書きません。

```sh
tabledoc export --json description.json
tabledoc export --json - | jq '.tables[].name'
```

JSON は JSON Schema [`https://tabledoc.queria.io/schemas/description/v1.json`](https://tabledoc.queria.io/schemas/description/v1.json) に従い、`$schema` でそれを示します。中身は [`tabledoc.read`](/ja/spec/python) が返すものと同じで、書き手がどう書けるかを知らなくても読める形にそろえてあります。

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

- 人が読むテキスト (データセット・スキーマ・テーブル・列の `title`・`title_reading`・`description`・`topics`・`synonyms`) は、いつも BCP 47 のタグからテキストへのマップです。テキストだけで書いた値はデータセットの `language` のタグの下に、`language` が無いときは `und` の下に入ります ([言語](/ja/spec/files#言語))
- ライセンスと出典は、いつも項目全体です。`id` だけで書いたものは、それを定義した項目か、tabledoc が知っているライセンスなら tabledoc の項目になります ([ライセンス・出典・作成者](/ja/spec/files#ライセンス出典作成者))
- `documents` と `image` は `files` のパス、つまりデータセットの中のパスです ([文書](/ja/spec/documents#データセットの中のパス))。ファイル名が `README.md` の文書がガイドです。ファイルの中身は JSON に入れません。どの中身かは `sha256` で示します
- dbt が作るテーブルには `materialized` と `source_path` も入り、`sql` と `depends_on` は dbt が作ったものです ([dbt のプロジェクト](/ja/spec/dbt))
- `source` はファイルを読んだ Git のコミットを示します。Git の外と `--no-source` では入れません。`dependencies` は SQL が読むほかのデータセットで、無いときは入れません
- 値の無いキーは入れません。テーブルは `schema`・`name` の順に並べ、キーの順も決まっています。同じファイルからは同じバイト列を書きます
- 構造 (型・NULL・行数・ビューかどうか) は入れません。データストアが持っています
