---
title: カタログからファイルを書く
sidebar:
  label: dump
description: "tabledoc dump: DuckLake のカタログが持つ説明をファイルに書きます。"
---

`tabledoc dump` は、カタログが持つ説明のファイルを書きます。`tabledoc.yml`、説明のあるテーブルごとのテーブルのファイル、`files` テーブルの各ファイル (そのパスに) です。書いたファイルを `tabledoc load` で読むと、同じテーブルになります。

```bash
tabledoc dump --ducklake work.sqlite --out description/
```

- `--ducklake`: カタログ (既定は `FDL_WORKING`)。`--schema`: 説明のあるスキーマ (既定は `_tabledoc`)。`--out`: 書くフォルダ (既定は今のフォルダ)。`.fdl/` の外でなければなりません
- `--files`: `files` テーブルのファイルの置き場所。`<files>/<sha256>` で読みます。フォルダか http(s) の URL です。既定は、fdl の作業用メタデータについて `fdl status --json` が返す `remote` の `assets/` です。各ファイルは sha256 と `bytes` で照合し、`bytes` を超えては読みません
- `--name`: `tabledoc.yml` の `name`。既定は `dataset` テーブルの `name`、無ければリポジトリの URL の最後の部分、それも無ければカタログのファイル名から拡張子を除いたものです
- フォルダに同じファイルがあると、`--force` を付けない限り何も書きません
- カタログのパスがフォルダの外を指すとき、フォルダ内のシンボリックリンクを通るとき、隠しファイルや隠しフォルダ (`.` で始まる部分があるもの。`.git/` や `.env` など) を指すとき、`\`、`:`、制御文字を含むとき、Windows で書けない名前 (`con`、`nul.md`、空白か `.` で終わる名前) を含むときは、何も書かずにエラーにします。`files` テーブルのファイルが、tabledoc や dbt が設定として読むファイル (`tabledoc.yml`、`*.tabledoc.yml`、`dbt_project.yml`、`profiles.yml`。大文字と小文字は区別しません) のときも同じです
- テーブルのファイルは `<schema>/<table>.tabledoc.yml` に書きます。ファイルはデータセットの中のパスのまま書き、フォルダの Markdown (`README.md` を先頭に) を、そのフォルダが説明する対象の `documents` に並べます。ルートの `README.md` は並べなくてもデータセットの説明です
- 文字列は、1 つの言語だけでそれがデータセットの `language` なら文字列だけで、それ以外は対応で書きます
- ライセンスと出典は、最初に使う場所 (データセット、次にテーブルを名前の順) に全部書き、その後は `id` だけを書きます。`id` しか持たないライセンスは `id` だけを書きます
- テーブルに無いものは書きません。`annotations` と、dbt の `profiles.yml` から取る SQL が読むほかのデータセットです。`--hide-undescribed` だけが書いたテーブルにはテーブルのファイルを作りません。`sql` と `depends_on` は `source_path` の無いテーブル (dbt で作らないテーブル) にだけ書きます
