---
title: ファイル
sidebar:
  label: ファイル
description: "tabledoc.yml、テーブルのファイル、ファイルとテーブルの対応、ライセンス・出典・作成者、言語を定めます。"
---

パスは `tabledoc.yml` のあるフォルダ (以下ルート) からの相対パスです。

```
tabledoc.yml              データセット (名前は固定)
README.md                 データセットの概要 (任意)
<schema>/<table>.tabledoc.yml   テーブル
<schema>/<table>.md             テーブルのガイド (任意)
```

1 つのテーブルの説明を 1 つのファイルに書き、どのテーブルの説明かはファイルの名前と置き場所で決めます。ほかの文書は `documents` にパスを並べるので ([ガイドと文書](/ja/spec/documents))、ルートの中のどこに置いてもかまいません。

dbt のプロジェクトでは、テーブルのファイルをモデルの `.sql` の隣に置きます。`<model>.sql` の隣の `<model>.tabledoc.yml` と `<model>.md` です。dbt の yml にはテストなどビルドに要るものだけを書けます ([dbt のプロジェクト](/ja/spec/dbt))。

`.` で始まるフォルダと、`target/`・`dbt_packages/`・`node_modules/`・`.venv/` は読みません。

## tabledoc.yml

データセット 1 つの説明です。

```yaml
$schema: https://tabledoc.queria.io/schemas/dataset/v1.json
name: boj
title: 日本銀行 時系列統計
title_reading: ニチギンジケイレツトウケイ
description: 日本銀行の時系列統計データ検索サイトの全ての統計です。
language: ja
topics: [日本銀行, 金利, 物価]
synonyms: [日銀統計]
update_frequency: irregular
licenses:
  - id: boj-copyright
    title: 日本銀行 著作権・免責事項
    url: https://www.boj.or.jp/about/copyright.htm
sources:
  - id: search-site
    title: 日本銀行 時系列統計データ検索サイト
    url: https://www.stat-search.boj.or.jp/
contributors:
  - id: boj
    title: 日本銀行
    url: https://www.boj.or.jp/
    roles: [rightsHolder]
distributions:
  - id: csv
    title: 全系列の CSV
    url: https://example.com/boj/series.csv
    format: text/csv
    tables: [timeseries.series]
spatial_coverage: [JP]
image: docs/cover.png
schemas:
  - name: timeseries
    title: 時系列統計
  - name: staging
    hidden: true
documents:
  - docs/methodology.md
```

| キー | 必須 | 内容 |
| --- | --- | --- |
| `$schema` | 必須 | 書式とバージョン |
| `name` | 必須 | データセットの名前。`^[a-z0-9](?:[a-z0-9._-]*[a-z0-9])?$` |
| `title`・`title_reading`・`description`・`topics`・`synonyms`・`homepage`・`language`・`issued`・`update_frequency` | | `title_reading` はタイトルの読み (日本語ならカタカナなど) です。`synonyms` は検索に使う別名です。`homepage` はリポジトリ以外のデータセットの Web ページで、無ければ書きません。`language` は BCP 47 のタグで、言語を付けずに書いた文字列の言語です ([言語](/ja/spec/files#言語))。`issued` は暦にある日付で、`YYYY-MM-DD` と書きます (`2026-02-30` や `2026/12/01` はエラーです)。`update_frequency` は `continuous`・`daily`・`weekly`・`monthly`・`quarterly`・`yearly`・`irregular` のどれかです |
| `repository` | | データセットのソースコードのリポジトリの URL。例: `https://github.com/queria-io/dataset-boj`。省くと、テーブルを書くプログラムは Git から補ってかまいません ([load](/ja/spec/ducklake/load) は `origin` を使います) |
| `licenses`・`sources`・`contributors`・`distributions`・`temporal_coverage`・`spatial_coverage` | | [ライセンス・出典・作成者](/ja/spec/files#ライセンス出典作成者)、[地域](/ja/spec/files#地域)。`licenses`・`sources` と期間・地域は、テーブルのファイルに書くとそのテーブルだけの値になります |
| `image` | | データセットを表す画像のパス。文書と一緒に送り、ルートからのパスのまま置きます |
| `schemas` | | `name`・`title`・`title_reading`・`description`・`topics`・`synonyms`・`hidden`・`documents` (スキーマの文書) |
| `documents` | | データセットの文書のパス |
| `annotations` | | ほかの読み手のキー。読み手の名前ごとに書きます ([ほかの読み手のキー](/ja/spec/semantics#ほかの読み手のキー)) |

`schemas[].hidden: true` を指定すると、そのスキーマのすべてのテーブルとビューが一覧と検索から外れます。テーブルに `hidden: false` を指定しても、スキーマの設定が優先されます。SQL でデータを参照できます。

## テーブルのファイル

テーブル 1 つの説明です。名前が `<table>.tabledoc.yml` で、`$schema` が `https://tabledoc.queria.io/schemas/table/v1.json` の YAML をテーブルのファイルとして読みます。ほかの YAML (dbt の yml など) はテーブルのファイルとして読みません。キーは dbt の `models:` の 1 項目と同じで、dbt に無いキー (`title`・`primary_key`・`sources` など) は同じ階層に並べます。

```yaml
$schema: https://tabledoc.queria.io/schemas/table/v1.json
name: series
title: 系列の一覧
description: |-
  検索サイトの全 DB の系列の一覧です。1 行が 1 系列です。
primary_key: [db, series_code]
sources: [search-site]
columns:
  - name: db
    title: DB 名
    description: databases の db と同じ
    dimension: categorical
  - name: series_code
    title: 系列コード
  - name: last_update
    title: 最終更新日
    dimension: time
    granularity: day
```

| キー | 内容 |
| --- | --- |
| `name` | テーブル名。書くときはファイル名と同じにします ([テーブルとの対応](/ja/spec/files#テーブルとの対応)) |
| `title`・`title_reading`・`description`・`topics`・`synonyms` | `topics` は GitHub のリポジトリのトピックと同じものです |
| `hidden` | `true` にすると、一覧と検索に出しません。ほかのテーブルが読むだけのテーブルなどに使います。既定は `false` です |
| `primary_key` | 1 行を識別する列の並び。テーブルが `columns` を書いているとき、その中に無いキーの列は警告になります。綴りの誤りの可能性が高いためです |
| `licenses`・`sources`・`temporal_coverage`・`spatial_coverage` | データセットと違うときだけ書きます |
| `sql`・`depends_on` | dbt で作らないテーブルの、元の SQL と元のテーブル |
| `documents` | テーブルの文書のパス |
| `columns` | `name`・`title`・`title_reading`・`description`・`topics`・`synonyms`・`asset` と、semantic のキー (`entity`・`dimension`・`granularity`) |
| `metrics` | 集計のしかた ([semantic](/ja/spec/semantics)) |
| `annotations` | ほかの読み手のキー |

型・NULL・行数は書きません。構造はデータの置き場が持ちます。

`asset: true` は、列の値がその行に属するファイルのパスであることを表します。

## テーブルとの対応

- 名前と置き場所で決めます。`<schema>/<table>.tabledoc.yml` は `<schema>.<table>` を説明します。ルートの直下に置いたファイルは `main` スキーマです
- dbt のプロジェクトでは、モデルのファイル (`<model>.sql`、Python のモデルは `<model>.py`) の隣の `<model>.tabledoc.yml` がそのモデルのテーブルを説明します。テーブル名はモデルの `schema` と `alias` で決まります。隣にモデルの無いテーブルのファイルはエラーです
- それ以外の場所に置いたテーブルのファイルと、ファイル名と違う `name` はエラーです
- dbt はモデルのパスの下の yml をすべて構文解析し、テーブルのファイルの `sources` を dbt の `sources:` として読もうとします。テーブルのファイルを置く dbt のプロジェクトは、`.dbtignore` に `*.tabledoc.yml` を書きます。書いていないとエラーです

## ライセンス・出典・作成者

ライセンス・出典・作成者には、それぞれ `id` を付けます。短く、変えず、データセットの中で重複しない値にします。テーブルは `id` で参照するので、タイトルを直しても参照する側は変わりません。

```yaml
licenses:
  - CC-BY-4.0                       # id だけ
  - id: boj-copyright
    title: 日本銀行 著作権・免責事項
    url: https://www.boj.or.jp/about/copyright.htm
sources:
  - id: search-site
    title: 日本銀行 時系列統計データ検索サイト
    url: https://www.stat-search.boj.or.jp/
```

- 1 つの項目は `tabledoc.yml` かいずれかのテーブルのファイルに 1 回だけ全部書き、ほかの場所では `id` だけを書きます (`sources: [search-site]`)
- 同じ `id` の項目とキーがすべて一致する項目 (`{id, title, url}` に対する `{id, url}` など) は、その項目を参照します。同じ `id` でキーの値が違う項目を書くとエラーです
- SPDX の識別子があるライセンスは、それを `id` にします。tabledoc は [`licenses.json`](https://github.com/queria-io/tabledoc/blob/main/src/tabledoc/licenses.json) にあるライセンスの題・URL・条件を持っています。一部の SPDX のライセンスと、`JP-PDL-1.0` など SPDX の識別子が無い利用規約です。これらの `id` のライセンスは `id` だけを書き、残りは tabledoc が埋めます。ほかのキーを書いたときは tabledoc の値を使い、警告を出します
- `id` だけを書いたライセンスで、どこにも定義が無く tabledoc も知らないものは、`id` だけのライセンスとして扱います。どこにも定義の無い出典の `id` はエラーです
- ライセンスは `{id, url, title, commercial_use, share_alike, attribution_required}`、出典は `{id, title, url}`、作成者は `{id, title, url, roles}` です。作成者はデータセットにだけ書きます
- `roles` は ISO 19115-1 の役割 (`CI_RoleCode`) から選びます。`resourceProvider`・`custodian`・`owner`・`user`・`distributor`・`originator`・`pointOfContact`・`principalInvestigator`・`processor`・`publisher`・`author`・`sponsor`・`coAuthor`・`collaborator`・`editor`・`mediator`・`rightsHolder`・`contributor`・`funder`・`stakeholder` です。ほかの役割はエラーです
- `distributions` は、データセットをダウンロードできる形で公開しているファイルです。`{id, title, url, format, tables}` で、`id` と `url` は必須です。`format` はメディアタイプ (`text/csv`) か形式の名前 (`Parquet`) です。`tables` はファイルが持つテーブルを `<schema>.<table>` で並べます。ここで説明していないテーブルは警告になります。読み手は列の名前と型をテーブルから取るので、テーブルを 1 つ持つファイルはそのテーブルとして読めます。データセットにだけ書きます。同じ `id` を 2 回書くとエラーです

## 地域

`spatial_coverage` は、データが対象とする地域の並びです。地域は次のどれかで書きます。

- 国: ISO 3166-1 alpha-2 のコード (`JP`、`US`)
- 国の下位区分: ISO 3166-2 のコード (東京都は `JP-13`、カリフォルニア州は `US-CA`)
- 日本の市区町村: 6 桁の地方公共団体コード (東京都千代田区は `131016`)。[識別子](/ja/spec/identifiers#city) の `city` のコード体系です
- 世界全体と、その中の地域: [UN M49](https://unstats.un.org/unsd/methodology/m49/) の地理上の地域の 3 桁のコード (世界全体は `"001"`、ヨーロッパは `"150"`、アジアは `"142"`)。YAML が文字列として読むように、引用符で囲みます
- 欧州連合: `EU`

ほかの書き方はエラーです。M49 の国のコード (`392`) と、地理上の地域でない集まりのコード (後発開発途上国の `199`) もエラーです。機関の加盟国のように地域でない集まりは、国を並べます。データを覆う最も小さい地域を書き、全国を対象とするときは国を書きます。

`temporal_coverage` は、データが対象とする期間 `{start, end}` です。それぞれ ISO 8601 の形で、年 (`2020`)・月 (`2020-04`)・日 (`2020-04-01`) のどれかを書きます。年は数で書いても構いません。更新が続いている間は `end` を空にします。ほかの書き方はエラーです。

## 言語

人が読む文字列は、複数の言語で書けます。値を BCP 47 のタグから文字列への対応で書くか、文字列だけを書きます。文字列だけのときは、データセットの `language` の言語として読みます。

```yaml
language: ja
title:
  ja: 日本銀行時系列統計
  en: Bank of Japan time-series statistics
topics:
  ja: [日本銀行, 金利]
  en: [Bank of Japan, interest rates]
columns:
  - name: db
    title: {ja: データベース, en: Database}
    description: databases の db と同じ
```

- データセット・スキーマ・テーブル・列の `title`・`title_reading`・`description`・`topics`・`synonyms` は、どちらの形でも書けます。一覧はタグから一覧への対応にします
- 何かを指す値と、決まった語彙から選ぶ値は、値を 1 つだけ持ちます。`name`・`repository`・`primary_key`・`entity`・`language`・`$schema`・`issued`・`update_frequency`・`dimension`・`granularity`・`agg`・`expr`・`sql`・`depends_on`・`id`・`roles`・`format`・`hidden`・`image`・`spatial_coverage`・`temporal_coverage` と、`documents` のパスです。言語ごとに変えると、同じテーブル・列・ファイルを指せなくなるためです
- ほかの文字列は `language` の言語で 1 つだけ書きます。`homepage`、ライセンス・出典・作成者・`distributions` の `title`・`url`、metric の `description` です。ライセンスと出典の名前は、配布元が付けた名前を書きます。対応で書くとエラーです
- `annotations:` の下のキーは、それぞれの読み手が決めます
- タグは BCP 47 として検査します。文字列が 1 つも無い対応はエラーです
- dbt のプロジェクトの yml では、`description` は文字列だけで、`language` の言語として読みます。dbt はそこに対応を受け付けません
- `tabledoc.read` はこれらの値を常に対応で返します。文字列だけの値は `{<language>: 文字列}`、`language` が無ければ `{und: 文字列}` になります
