---
title: semantic
sidebar:
  label: semantic
description: "識別子・ディメンション・メトリクスと、ほかの読み手のキーを定めます。"
---

列の意味は、dbt-core 1.12 以降のセマンティックレイヤーの書き方 (列に直接書く形) に合わせます。特定の読み手のキーではなく、tabledoc 自身のキーです。

| キー | 値 | 意味 |
| --- | --- | --- |
| `entity` | コード体系の名前 (`corporate_number`・`city` など) | 列が識別子であることを示します。値がそのコード体系から取られているので、同じコード体系を書いたほかのテーブルやデータセットの列と結合できます。当てはまるものがあれば[識別子](/ja/spec/identifiers)の名前を使います。行を識別するかどうかは主キーで示します |
| `dimension` | `categorical` か `time` | 絞り込み・グループ分けに使う列。`categorical` は、何を数えたか・どの種類の行かを決まった値で分ける列です (指標・業種・年齢階級・性別など)。場所や組織を表す列には、コードでも名前でも書きません (メッシュコード・都道府県名・会社名など。ほかのテーブルと結合できるコードには `entity` を書きます)。真偽値の列にも書きません。年の列は `dimension: time` にします。`time` は日付や期間の列です |
| `granularity` | `day`・`month`・`year` など | `dimension: time` の列の細かさ |
| `metrics` (テーブル) | `[{name, agg, expr, description}]` | 集計のしかた。`agg` は `sum`・`max`・`count_distinct` など |

dbt で `metrics` を書くにはセマンティックレイヤー (`semantic_model: true` と time spine) が要ります。セマンティックレイヤーを使わないプロジェクトでも、列の `entity`・`dimension` は書けます。

## ほかの読み手のキー

特定の読み手だけが使うキーは、`tabledoc.yml`・テーブルのファイル・列の `annotations: {<読み手>: {...}}` に書きます。tabledoc は中身を検査せず、書いたとおりに返し、テーブルには書きません。どの読み手も使えるキーは、tabledoc の語彙に入れます。
