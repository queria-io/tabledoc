---
title: semantic
sidebar:
  label: semantic
description: "識別子・ディメンション・メトリクスと、ほかの読み手のキーを定めます。"
---

列の意味は、dbt-core 1.12 以降のセマンティックレイヤーの書き方 (列に直接書く形) に合わせます。特定の読み手のキーではなく、tabledoc 自身のキーです。`granularity` と `agg` の値は dbt のもので、それ以外の値はエラーです。

| キー | 値 | 意味 |
| --- | --- | --- |
| `entity` | コード体系の名前 (`corporate_number`・`city` など) | 列が識別子であることを示します。値がそのコード体系から取られているので、同じコード体系を書いたほかのテーブルやデータセットの列と結合できます。当てはまるものがあれば[識別子](/ja/spec/identifiers)の名前を使います。行を識別するかどうかは主キーで示します |
| `dimension` | `categorical` か `time` | 絞り込み・グループ分けに使う列。`categorical` は、値ごとに行を絞り込んだりグループに分けたりできる列です (指標・業種・年齢階級・性別・会社名・地名など)。ほかのテーブルと結合できるコード (メッシュコード・法人番号など) には、代わりに `entity` を書きます。真偽値の列には書きません。年の列は `dimension: time` にします。`time` は日付や期間の列です |
| `granularity` | `nanosecond`・`microsecond`・`millisecond`・`second`・`minute`・`hour`・`day`・`week`・`month`・`quarter`・`year` のどれか | `dimension: time` の列の細かさ。年度は `year` とし、年度の始まる月は列の `description` に書きます |
| `metrics` (テーブル) | `[{name, agg, expr, description}]` | 集計のしかた。`agg` は `sum`・`max`・`min`・`count`・`count_distinct`・`sum_boolean`・`average`・`median`・`percentile` のどれか |

dbt で `metrics` を書くにはセマンティックレイヤー (`semantic_model: true` と time spine) が要ります。セマンティックレイヤーを使わないプロジェクトでも、列の `entity`・`dimension` は書けます。

## ほかの読み手のキー

特定の読み手だけが使うキーは、`tabledoc.yml`・テーブルのファイル・列の `annotations: {<読み手>: {...}}` に書きます。tabledoc は中身を検査せず、書いたとおりに返し、テーブルには書きません。どの読み手も使えるキーは、tabledoc の語彙に入れます。
