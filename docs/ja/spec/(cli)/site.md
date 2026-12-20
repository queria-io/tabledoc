---
title: 静的サイトを書き出す
sidebar:
  label: 静的サイト
description: "tabledoc export --site: 人が読む HTML と、AI が読む Markdown・llms.txt を持つデータセットの静的サイトを書き出します。"
---

`tabledoc export --site <フォルダ>` は、`validate` と同じく説明を検査してから、データセットの静的サイトを書き出します。[Markdown](/ja/spec/markdown) のページごとに HTML のページを 1 つ書き、隣に Markdown を置きます。ほかに `llms.txt` と検索の索引を書きます。人は HTML を、AI アシスタントは Markdown を読み、どちらも `index.html` か `llms.txt` からページをたどれます。フォルダはそのまま公開できます (GitHub Pages など)。

```bash
tabledoc export --site site/
```

サイトはファイルだけから作ります。データベースに接続せず、データに SQL を実行しません。サイトを書き直すまでページは変わりません。型・NULL の可否・行数は説明に含まれないので、ページにも書きません。

| ファイル | 内容 |
| --- | --- |
| `export --markdown` のすべてのファイル | 同じパスに同じファイル: `README.md`、`<schema>/README.md`、`<schema>/<table>/README.md` と `files` のほかのファイル |
| `index.html` | データセットのページ。`README.md` と同じ内容と、構造化データとしてのデータセット（[構造化データ](#構造化データ)） |
| `<schema>/index.html` | スキーマのページ。`<schema>/README.md` と同じ内容 |
| `<schema>/<table>/index.html` | テーブルのページ。`<schema>/<table>/README.md` と同じ内容 |
| `<path>.html` | ほかの Markdown の文書ごとのページ (`methodology.md` には `methodology.html`) |
| `llms.txt` | AI アシスタント向けのサイトの索引 ([llms.txt](#llmstxt)) |
| `search.json` | 検索の索引 ([検索](#検索)) |

## ページ

- HTML のページは、隣の Markdown と同じ内容を同じ順で表示します。Markdown は AI アシスタント向けのページ、HTML は人向けのページです
- 各ページには、`index.html` へリンクするデータセットの名前、検索欄、データセットからそのページまでのパス (データセット・スキーマ・テーブル)、Markdown へのリンクを置きます。`<head>` には名前、説明の最初の段落 (`<meta name="description">`)、Markdown への `<link rel="alternate" type="text/markdown">` を書きます
- テーブルのページは、読み手が最初に必要とするものから始めます。名前、説明 (1 行が何か)、ライセンス、出典、更新頻度です。次に列を置き、その後にメトリクス、読むテーブルと読まれるテーブル、SQL を置きます。SQL は折りたたみます
- 列の表の各列にはアンカー `column-<name>` を付けます
- `entity` のある列には、同じ `entity` の列を持つデータセットの中のほかのテーブル (結合できるテーブル) をリンクで並べます。Markdown にも同じものを書きます
- ガイドと文書は Markdown (CommonMark と表) として表示します。中に書いた HTML は文字として表示します。ページのある Markdown の文書へのリンクはそのページを指します (`README.md` は `index.html`)。ほかのリンクはそのままです
- 文はデータセットの `language` で書きます (Markdown と同じ)。ページの `lang` もその言語にします。見出しなどのラベル (Columns、Primary key など) は英語です
- 各ページはスタイルとスクリプトを自分の中に持ちます。ほかに必要なファイルは `search.json` だけです

## llms.txt

非表示のスキーマとそのテーブルは、データセットの一覧ページと `llms.txt` のテーブル一覧に載りません。個別のページは URL から開けます。

[llms.txt](https://llmstxt.org/) の形のサイトの索引です。データセットの名前を `#` に、説明の最初の段落を引用に書き、ライセンスと出典を続けます。その後に `## Tables` として各テーブルの Markdown へのリンクと説明の最初の段落を、`## Documents` として文書を並べます。リンクはサイトからの相対パスです。

## 構造化データ

`index.html` は、データセットを schema.org の [`Dataset`](https://schema.org/Dataset) として JSON-LD（`<script type="application/ld+json">`）で持ちます。Google データセット検索など、これを読む検索エンジンがデータセットを一覧に載せられます。文はデータセットの `language` で書き、値の無いキーは書きません。

| schema.org | 元のキー |
| --- | --- |
| `name` | `title`。無ければ `name` |
| `alternateName` | `synonyms` |
| `description` | `description` |
| `keywords` | `topics` |
| `inLanguage` | `language` |
| `url` | `homepage` |
| `license` | ライセンスごとに `CreativeWork`。`title`（無ければ `id`）と `url` |
| `isBasedOn` | 出典ごとに同じ形の `CreativeWork` |
| `distribution` | 配布ファイルごとの `DataDownload`。`title` を `name`、`url` を `contentUrl`、`format` を `encodingFormat` に入れる |
| `creator`・`publisher`・`contributor` | 作成者ごとに `title` と `url` を持つ `Organization`。`roles` の最初の該当する役割が `author` か `originator` なら `creator` に、`publisher` なら `publisher` に、どちらも無ければ `contributor` に入れる |
| `datePublished` | `issued` |
| `temporalCoverage` | `temporal_coverage` を `<start>/<end>` で。終わりが開いていれば `..` |
| `spatialCoverage` | `spatial_coverage` |

## 検索

`search.json` は検索欄で見つかるものの一覧で、サイトを書き出すときに作ります。各項目は `{kind, name, title, text, path}` です。

- `kind` は `dataset`・`schema`・`table`・`column`・`document` のどれか
- `name` は名前 (`<schema>.<table>`、`<schema>.<table>.<column>`、文書はデータセットの中のパス)、`title` は表示名、`text` は説明の最初の段落・topics・synonyms・`entity`
- `path` はページのサイトからの相対パス。列は `<schema>/<table>/index.html#column-<name>`
- `hidden: true` のスキーマ、テーブル、その列は含めません

検索欄は、入力した語をすべて `name`・`title`・`text` のどれかに含む項目を、大文字と小文字を区別せずに表示します。`search.json` をサイトから読むので、HTTP で配信したサイトで動きます。ディスクから直接開いたページでは動きません。

## 書き出し

- `export --markdown` と同じ決まりに従います。フォルダに同じパスのファイルがあると `--force` を付けない限り何も書きません。フォルダには `.tabledoc-export` を書きます。エラーがあると (`--strict` では警告も) 何も書きません
- サイトが書くパス (`index.html`、`llms.txt`、`search.json`、文書の `.html`) にデータセットのファイルがあるとエラーです
- 同じページになる Markdown のファイルが 2 つある (同じフォルダの `README.md` と `index.md`) とエラーです
