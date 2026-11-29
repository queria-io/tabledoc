---
title: データを数える
sidebar:
  label: profile
description: "tabledoc profile: DuckLake のカタログのデータを数えて、プロファイルのテーブルに書きます。"
---

`tabledoc profile` は DuckLake のカタログのテーブルとビューを SQL で数え、[プロファイルのテーブル](/ja/spec/ducklake#プロファイル) を説明のスキーマに書きます。

```bash
tabledoc profile --ducklake lake.sqlite
```

- `--ducklake`: カタログ (既定は `FDL_WORKING`)。`--data-path`: データファイルの場所 (既定は `FDL_DATA_PATH`、無ければカタログ自身のもの)。`--schema`: 説明のスキーマ (既定は `_tabledoc`)
- 説明のスキーマのテーブルと、`tables` で `hidden` が true のものを除き、すべてのテーブルとビューを数えます。ビューはクエリが返す行から数えます
- 数値と日付・時刻は `min` と `max` を (NaN と無限大のときは持ちません)、数値・文字列・日付・時刻は `distinct_count` と `column_values` を持ちます。`null_count` はすべての列が持ちます。これらのリスト・配列・構造体はどれにも当たりません。1,000,000 行を超えるテーブルでは、2,000 を超える `distinct_count` は推定値です
- 読めないテーブルとビュー (クエリが失敗するビューなど) はプロファイルを持たず、警告を出します。ほかのテーブルとビューはそのまま数えます
- 書いたあとの 3 つのテーブルは、数えた行だけを持ちます。無くなったテーブルの行は削除します
- `fdl clone` の作った作業用メタデータには書かず、エラーにします。fdl が各バージョンのプロファイルを書くためです
