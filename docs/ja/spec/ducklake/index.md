---
title: テーブル
sidebar:
  label: テーブル
description: "DuckLake のカタログで説明を持つスキーマ _tabledoc のテーブルを、役割ごとに定めます。"
---

説明をテーブルで表したものです。データと同じ DuckLake のカタログの、スキーマ `_tabledoc` のテーブルに置きます。`tabledoc load` が書き、`tabledoc dump` がそこからファイルを書き戻します。テーブルは第三正規形です。どのセルも値を 1 つだけ持ち (一覧・STRUCT・JSON を持たない)、1 つの事実は 1 つのテーブルの 1 行にだけあります。

- 行が何についてのものかは `schema_name`・`table_name`・`column_name` で表します。当たらない段は `''` です。データセットの行は 3 つとも `''`、スキーマの行は `table_name` と `column_name` が `''`、テーブルの行は `column_name` が `''` です
- ほかのテーブルの行を指す列の名前は「指す先のテーブルの単数形_その主キー」にします (`license_id`・`source_id`・`contributor_id`)
- テーブル名は複数形です。キーごとに 1 行を持つ `dataset` だけは単数形です
- データベースの外部キーは使いません。書き手は、各行が指す行のあることを確認してから書きます
- テーブルは今の説明だけを持ちます。過去のバージョンはカタログが持ちます
- `descriptions`・`topics`・`synonyms` は、データセット・スキーマ・テーブル・列のどれかについての行です。`table_licenses`・`table_sources`・`table_areas` は、データセットかテーブルについての行です
- `position` は書いた順番で、0 から数えます
- ファイルで日付や数値で書いた値 (`issued`・`temporal_start`) は文字列で持ちます
- `files` は、文書とそれが指すファイルを sha256 で示します。ファイルそのものは、カタログかその横に置きます (FDL ではデータセットの asset)
- テーブルは、説明した列と主キーの列ごとに `columns` の行を持ちます
- 列がファイルのパスを持つかどうか (`asset`) はこれらのテーブルに書きません。カタログが持ちます (FDL では宣言)

## 説明する対象

データセット・スキーマ・テーブル・列と、テーブルの集計方法です。

| テーブル | 主キー | ほかの列 |
| --- | --- | --- |
| `dataset` | `key` | `value`。キーは `name`・`language`・`homepage`・`repository`・`issued` (`YYYY-MM-DD`)・`update_frequency`・`image` (`files` の `path`)・`temporal_start`・`temporal_end` です |
| `schemas` | `schema_name` | |
| `tables` | `schema_name`・`table_name` | `hidden` (説明に `true` と書かない限り `false`)・`temporal_start`・`temporal_end`・`sql`・`source_path` |
| `columns` | `schema_name`・`table_name`・`column_name` | `key_position` (主キーの中での列の位置。0 から数え、主キーに無い列は NULL)・`entity` (値のコード体系の名前。`city` など)・`dimension` (`categorical` か `time`)・`granularity` |
| `metrics` | `schema_name`・`table_name`・`metric_name` | `agg`・`expr`・`description` |

## 文章

言語ごとの題・説明と、検索に使う語です。

| テーブル | 主キー | ほかの列 |
| --- | --- | --- |
| `descriptions` | `schema_name`・`table_name`・`column_name`・`language` | `title`・`title_reading`・`description` |
| `topics` | `schema_name`・`table_name`・`column_name`・`language`・`topic` | |
| `synonyms` | `schema_name`・`table_name`・`column_name`・`language`・`synonym` | |

## 権利と出典

ライセンス・出典・作成者・配布ファイルと、それぞれが当たるテーブルです。

| テーブル | 主キー | ほかの列 |
| --- | --- | --- |
| `licenses` | `id` | `url`・`title`・`commercial_use`・`share_alike`・`attribution_required` |
| `table_licenses` | `schema_name`・`table_name`・`license_id` | `position` |
| `sources` | `id` | `title`・`url` |
| `table_sources` | `schema_name`・`table_name`・`source_id` | `position` |
| `contributors` | `id` | `title`・`url`・`position` |
| `contributor_roles` | `contributor_id`・`role` | |
| `distributions` | `id` | `title`・`url`・`format`・`position` |

## 範囲・系譜・ファイル

テーブルが対象とする地域、テーブルが読むテーブル、文書です。

| テーブル | 主キー | ほかの列 |
| --- | --- | --- |
| `table_areas` | `schema_name`・`table_name`・`area` | `position` (`spatial_coverage` の地域) |
| `table_dependencies` | `schema_name`・`table_name`・`depends_on` | (このデータセットのテーブルは `<schema>.<table>`、ほかのデータセットのテーブルは `<dataset>.<schema>.<table>`) |
| `files` | `path` | `sha256`・`bytes`・`media_type` ([データセットの中のファイル](/ja/spec/documents#データセットの中のパス)) |

## 各テーブルの作り方

テーブルのうち `tables.sql`・`tables.source_path`・`table_dependencies` の 3 つは、テーブルの意味ではなく、テーブルをどう作ったかを示します。人は書きません。ツールがビルドから埋めます (`tabledoc load` が dbt の manifest から)。読み手はテーブルの系譜として表示します。ビルドは `sql` を前のバージョンと比較して、SQL の変わらないテーブルの作り直しを省けます。

## プロファイル

データから数えた値を持つテーブルが 3 つあります。読み手がその値で検索するためのもので、置くかどうかは任意です。人は書きません。プログラムがデータ (DuckLake や Iceberg の列の統計、または SQL の集計) から数えて書き、データが変わったらマージせずに書き直します (DuckLake のカタログでは `tabledoc profile` が書きます)。[FDL のプロファイル](https://fdl.queria.io/ja/spec/versions#profiles) と同じ値を同じ名前で持ちます。

| テーブル | 主キー | ほかの列 |
| --- | --- | --- |
| `table_profiles` | `schema_name`・`table_name` | `rows` |
| `column_profiles` | `schema_name`・`table_name`・`column_name` | `null_count`・`distinct_count`・`min`・`max` (文字列) |
| `column_values` | `schema_name`・`table_name`・`column_name`・`value` | `count`: その値を持つ行の数。異なる値が 2,000 個以下の列はすべての値、それより多い列は多い順に 10 個 |

FDL では、各バージョンのプロファイルを FDL 自身のファイルとして持ち、これらのテーブルには書きません。複数のデータセットをまたぐ検索は読み手が行います。読み手は各データセットのテーブルを集めて、自分の索引を作ります。
