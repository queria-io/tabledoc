---
title: コマンド
sidebar:
  label: コマンド
description: "参照実装 tabledoc のコマンド、共通のオプション、読む環境変数、終了コードを定めます。"
---

`tabledoc` コマンドは[形式](/ja/spec#仕様が定めるもの)の参照実装です。このページとこれ以降のページが定めること (オプション、環境変数、検査結果、終了コード、FDL) は tabledoc の動作で、形式には含みません。

- `tabledoc init`: DuckLake のカタログのテーブルと列から、書き手が書き始めるファイルを作ります ([カタログからファイルのひな形を作る](/ja/spec/ducklake/init))
- `tabledoc validate`: 書き手のファイルを検査します。カタログは読まないため、形式と dbt のビルドに合うかを検査し、テーブルとは照らし合わせません。説明したテーブルと列がすべてカタログにあるかは `tabledoc load` が検査します
- `tabledoc load`: 検査してから、説明を DuckLake のカタログのテーブルに書きます ([DuckLake のカタログに書く](/ja/spec/ducklake/load))
- `tabledoc dump`: カタログが持つ説明のファイルを書きます ([カタログからファイルを書く](/ja/spec/ducklake/dump))
- `tabledoc export --json`: 検査してから、説明を 1 つの JSON として書き出します ([JSON で読む](/ja/spec/json))
- `tabledoc export --markdown`: 検査してから、テーブルごとに 1 つの Markdown として書き出します ([AI のために Markdown を書き出す](/ja/spec/markdown))
- `tabledoc export --site`: 検査してから、人と AI が読むデータセットの静的サイトを書き出します ([静的サイトを書き出す](/ja/spec/site))

## オプション

`validate`・`load`・`export` は同じやり方でファイルを読み、次のオプションを共有します。

- `--root`: tabledoc.yml のフォルダ (既定: 今のフォルダ)
- `--manifest`: dbt の `manifest.json` (既定: ルートの下の `target/manifest.json`)
- `--profiles`: SQL が読むほかのデータセットのための、dbt の `profiles.yml` (既定: `DBT_PROFILES_DIR`、無ければルート)
- `--strict`: 警告でも失敗にします
- `--quiet`: info の検査結果を表示しません

`export` と `dump` はファイルを書きます。すでにあるファイルは置き換えず、何も書きません。置き換えるには `--force` を渡します。

## 環境変数

| 変数 | 読むコマンド | 意味 |
| --- | --- | --- |
| `FDL_WORKING` | `init`・`load`・`dump` | `--ducklake` が無いときのカタログ。fdl の作業用のメタデータです |
| `FDL_DATA_PATH` | `load` | `--data-path` が無いときの、新しいデータファイルの置き場所 |
| `FDL_TOKEN` | `load` | 非公開のデータセットのデータファイルを読むために、fdl の `remote` とその下の URL に送ります |
| `FDL_TOKEN_URL` | `load` | あるときは、`FDL_TOKEN` をこの URL の下にある `remote` (スキームとホストが同じで、パスが同じかその下) にだけ送ります。fdl と同じ決まりです |
| `DBT_PROFILES_DIR` | `validate`・`load`・`export` | `--profiles` が無いときの、dbt の `profiles.yml` のフォルダ |

## 検査結果と終了コード

tabledoc が見つけたことは、1 件 1 行で `<レベル>: <ファイル>: <メッセージ> [<コード>]` の形で標準エラーに書きます。`error` は形式の決まりを破っていること、`warning` は助言、`info` は知っておくとよいことです。コードとメッセージは tabledoc のバージョンによって変わることがあります。

エラーがあると終了コード 1 (`--strict` では警告も)、ファイルやカタログを読み書きできないときは 2 で終わります。
