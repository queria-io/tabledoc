---
title: DuckLake のカタログに書く
sidebar:
  label: load
description: "tabledoc load: 説明を検査し、DuckLake のカタログのテーブルに書きます。"
---

`tabledoc load` は `validate` と同じ検査をしてから、説明を [DuckLake](https://ducklake.select) のカタログの[テーブル](/ja/spec/ducklake)に書きます。スキーマは `_tabledoc` で、`--schema` で変えられます。fdl では、カタログは `fdl clone` が作る作業用メタデータで、`fdl commit` でバージョンにします。

```bash
tabledoc load --ducklake work.sqlite --out build/assets
fdl commit work.sqlite -m "..." --assets build/assets
```

- `--ducklake`: カタログ (既定は `FDL_WORKING`)。`--data-path`: 新しいデータファイルを置く場所 (既定は `FDL_DATA_PATH`、無ければ fdl の作業用メタデータについて `fdl status --json` が返す `data_path`)。HTTP のデータファイルは DuckDB の secret で読みます。カタログが fdl の作業用メタデータで `FDL_TOKEN` があるときは、`fdl status --json` が返す `remote` とその下の URL にそのトークンを送るので、非公開データセットのファイルも読めます。`FDL_TOKEN_URL` があるときは、その `remote` がその URL の下にあるときだけ送ります
- `--schema`: 書くスキーマ (既定は `_tabledoc`)
- dbt のプロジェクトで manifest が無いとき、カタログに dbt で作ったテーブル (`source_path` のあるテーブル) があり、説明に `sql` が無く、そのテーブルをすべて説明しているなら、`load` はその SQL を引き継ぐので、警告ではなく info として出します
- `--out`: `fdl commit --assets` に渡すフォルダも書きます。`files` テーブルの各ファイルを `files/<path>` に置きます。`--assets <フォルダ>` を付けると、その下のファイル (ビルドが作った asset の列のファイル) を `data/` にリンクします。フォルダは空か前の `load` が書いたもので、fdl だけが書く `.fdl/` の外でなければなりません
- `hidden: true` のスキーマでは、説明の有無にかかわらずすべてのテーブルとビューの `tables.hidden` を true にします
- `--hide-undescribed`: 説明の無いテーブルとビューにも `tables` の行を作り、`hidden` を true にします。dbt が作ったテーブルで、SQL のほかに説明がどこにも書かれていないものも `hidden` を true にします。書き込むスキーマと、`dataset`・`schemas`・`tables`・`columns`・`files` のテーブルをすべて持つスキーマ (以前の load が書いたスキーマなど) のテーブルには行を作りません
- 説明や主キーや配布ファイルの `tables` にあってカタログに無いテーブルと列、`varchar` でない `asset` の列はエラーです。名前は DuckDB と同じく大文字と小文字を区別せずに照合し、カタログの表記で書きます
- 列に入らない値と、指す先の行が無い行はエラーです。ファイルの決まり (`issued` が日付であることなど) は、`validate` と同じく先に検査します
- エラー (`--strict` では警告も) があると何も書きません
- 行は主キーごとに追加・更新・削除するので、`load` は値の違うセルだけを変えます。dbt のビルドが無いとき (説明に `sql` が無いとき) は、各テーブルの `sql`・`source_path`・`table_dependencies` をカタログから引き継ぎます
- `source_path` はそのテーブルを定義しているファイルの、`repository` のルートからのパス (dbt の `original_file_path` に、Git の作業コピーの中での `tabledoc.yml` のフォルダを前に付けたもの)、`sql` はそのテーブルを作った SQL です。判定できないときはどちらも NULL です。テーブルかビューかは書きません (カタログが持っています)
- ビューの行には `sql` と `table_dependencies` を書きません。ビューの SQL はメタデータが持ちます
- `repository` は `tabledoc.yml` の `repository`、無ければ Git の `origin` を https にしたものです
- 以前の tabledoc が書いた、この規約のものでないテーブル (`texts`) と、この規約のテーブルにある規約のものでない列は削除します。スキーマのほかのテーブルはそのまま残します
- カタログが `fdl clone` の作った作業用メタデータのとき (横に `<catalog>.fdl` フォルダがあるとき)、`load` は `fdl table` と `fdl dependency add` で FDL に宣言します (fdl-cli 0.44 以降の `fdl` が `PATH` にあることが必要です)。宣言するのは、各テーブルの `primary_key` と、asset の列 (`asset` が true の列) (ビューにはどちらも宣言しません)、`hidden` が true のテーブルとビューにプロファイルを作らないことと、説明したほかのテーブルにプロファイルを作ること、SQL が読むほかのデータセット (dbt の `profiles.yml` から) のうち URL がデータセットのもの (`/` で終わるもの) の依存先、それにこれらのテーブルの主キーと asset の列 `files.sha256` とプロファイルを作らないことです。`fdl table --json` と `fdl dependency list --json` と違うものだけを実行し、説明に無いものは FDL の宣言のまま残します
- コメント (`COMMENT ON`) は書きません
