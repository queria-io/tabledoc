---
title: Python から読む
sidebar:
  label: Python
description: "tabledoc.read が返す値を定めます。"
---

説明をほかの場所に送るプログラムや、別の形式に変えるプログラムは `tabledoc.read` で読みます。`validate` と同じ検査をして、説明を返します。

```python
from pathlib import Path

import tabledoc

report = tabledoc.Report()
d = tabledoc.read(tabledoc.Options(Path("shop")), report)  # tabledoc.yml のフォルダ
if report.failed:
    print(report.render())
d.dataset   # {"name": "boj", "title": …, "documents": ["README.md", "methodology.md"], "image": "docs/cover.png"}
d.schemas   # [{"name": "timeseries", "title": "Time series"}]
d.tables    # [{"schema": "timeseries", "name": "series", "sql": …, "depends_on": […], "documents": ["timeseries/series/README.md"], "columns": […]}]
d.files     # [File(path="README.md", sha256="…", bytes=1234, media_type="text/markdown", local="README.md"), …]
d.source    # {"repository": "https://github.com/…", "commit": "…", "path": "", "dirty": False}
d.dependencies  # {"other": {"url": "https://…"}}: SQL が読むほかのデータセット (SQL の中の名前 → URL)。FDL の tables.json の dependencies と同じ形
d.content(d.files[0])  # そのファイルの中身
d.to_dict()  # 説明全体。tabledoc export --json が書くもの
```

- `source` は Git の作業コピーから取ります。`repository` は `origin` の URL を https に直したもの (認証情報と `.git` を外す)、`commit` は HEAD、`path` はリポジトリのルートから tabledoc.yml のフォルダまでのパス、`dirty` はコミットしていない変更があるかです。Git の外と `Options(with_source=False)` では None です
- 文書はパスで参照します。`files` に、説明と一緒に送るファイル (文書とそれらが指すファイル) を[データセットの中のパス](/ja/spec/documents#データセットの中のパス)・sha256・大きさ・メディアタイプと、ルートからのパス `local` で並べます。`documents` (`schemas[].documents` も) の値は `files` のパスで、ファイル名が `README.md` のものがガイドです。`content` はデータセットに入れる中身を返します。Markdown の文書はリンクを書き換えた本文です
- `id` だけで書いたライセンスと出典は、それを定義した項目にして返します
- テーブルは `schema`・`name` の順に並べ、キーの順も決まっています。同じファイルからは同じ値を返します
- `to_dict()` は、[`tabledoc export --json`](/ja/spec/json) が書く JSON を `$schema` つきで返します
- 構造 (型・NULL・行数・ビューかどうか) は入れません
