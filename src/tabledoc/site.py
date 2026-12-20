"""tabledoc export --site: a static site of the dataset, for people and AI to read.

    every file of export --markdown, at the same path
    index.html next to each README.md   the same content, as HTML
    <path>.html for each other Markdown document
    llms.txt                            the site's index for AI assistants
    search.json                         the search index

The site is made from the description alone: it connects to no database. Each
page holds its own style and script; the search box reads search.json.
"""

from __future__ import annotations

import html
import json
import posixpath
import re
from pathlib import Path
from typing import Any
from urllib.parse import quote, unquote

from markdown_it import MarkdownIt
from markdown_it.token import Token

from . import languages, markdown, shape
from .description import README, Description
from .report import SpecError

LLMS = "llms.txt"
SEARCH = "search.json"


def _page_of(path: str) -> str:
    """The HTML page of a Markdown file: index.html for README.md, else <name>.html."""
    folder, name = posixpath.split(path)
    return posixpath.join(folder, "index.html" if name == README else name[: -len(".md")] + ".html")


def _relative(target: str, start: str) -> str:
    return posixpath.relpath(target, posixpath.dirname(start) or ".")


def _local(href: str) -> bool:
    return not re.match(r"^([a-z][a-z0-9+.-]*:|/|#)", href, re.I)


def _rewrite_links(tokens: list[Token], here: str, pages: set[str]) -> None:
    """Point each relative link to a Markdown file that has a page at its page."""
    for token in tokens:
        if token.children:
            _rewrite_links(token.children, here, pages)
        href = token.attrGet("href") if token.type == "link_open" else None
        if not isinstance(href, str) or not _local(href):
            continue
        target, hash_, fragment = href.partition("#")
        # markdown-it percent-encodes the href (spaces, non-ASCII), while the pages are by their plain paths.
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(here), unquote(target))) if target else ""
        if resolved in pages:
            token.attrSet("href", quote(_relative(_page_of(resolved), here)) + hash_ + fragment)


def _anchor_columns(tokens: list[Token]) -> None:
    """Give each row of the Columns table the anchor column-<name>."""
    section = ""
    for i, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag == "h2":
            section = tokens[i + 1].content
        if section != "Columns" or token.type != "tr_open" or tokens[i + 1].type != "td_open":
            continue
        code = next((c for c in tokens[i + 2].children or [] if c.type == "code_inline"), None)
        if code:
            token.attrSet("id", f"column-{code.content}")


def _fold_sql(body: str) -> str:
    return re.sub(
        r"<h2>SQL</h2>\n(<pre>.*?</pre>)", r"<details><summary>SQL</summary>\n\1</details>", body, count=1, flags=re.S
    )


_MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def _html(text: str, here: str, pages: set[str], *, table: bool) -> str:
    """The page's body. Only a table's page has the column anchors and the folded SQL."""
    tokens = _MD.parse(text)
    _rewrite_links(tokens, here, pages)
    if not table:
        return _MD.renderer.render(tokens, _MD.options, {})
    _anchor_columns(tokens)
    return _fold_sql(_MD.renderer.render(tokens, _MD.options, {}))


STYLE = """
:root{--fg:#1d1d1f;--muted:#6b6b70;--bg:#fff;--line:#e3e3e6;--code:#f5f5f7;--link:#0b57d0;color-scheme:light dark}
@media (prefers-color-scheme:dark){:root{--fg:#ececef;--muted:#a0a0a8;--bg:#141416;--line:#2c2c30;--code:#1f1f23;--link:#8ab4f8}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,sans-serif}
header,nav,main,footer{max-width:960px;margin:0 auto;padding:0 16px}
header{display:flex;gap:16px;align-items:center;flex-wrap:wrap;padding-top:12px;padding-bottom:12px;border-bottom:1px solid var(--line);position:relative}
header .home{font-weight:600;color:var(--fg);text-decoration:none}
#q{flex:1;min-width:160px;padding:6px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg);font:inherit}
#results{position:absolute;top:100%;right:16px;left:16px;margin:0;padding:0;list-style:none;background:var(--bg);border:1px solid var(--line);border-radius:6px;z-index:1}
#results:empty{display:none}#results a{display:block;padding:6px 10px}
nav{color:var(--muted);font-size:14px;padding-top:12px}nav a{color:var(--muted)}
a{color:var(--link)}code,pre{background:var(--code);border-radius:4px;font-size:14px}code{padding:1px 4px}
pre{padding:12px;overflow-x:auto}pre code{padding:0}
table{border-collapse:collapse;display:block;overflow-x:auto}th,td{border:1px solid var(--line);padding:4px 8px;text-align:left;vertical-align:top}
tr:target{background:var(--code)}hr{border:0;border-top:1px solid var(--line);margin:32px 0}img{max-width:100%}
details summary{cursor:pointer;font-weight:600}
footer{color:var(--muted);font-size:14px;padding-top:32px;padding-bottom:32px}
"""

SCRIPT = """
const q=document.getElementById("q"),out=document.getElementById("results"),root=q.dataset.root;let entries;
q.addEventListener("input",async()=>{
  entries??=await fetch(root+"search.json").then(r=>r.json()).catch(()=>[]);
  const words=q.value.toLowerCase().split(/\\s+/).filter(Boolean);
  const found=words.length?entries.filter(e=>words.every(w=>[e.name,e.title,e.text].join(" ").toLowerCase().includes(w))):[];
  out.replaceChildren(...found.slice(0,20).map(e=>{
    const li=document.createElement("li"),a=document.createElement("a");
    a.href=root+e.path;a.textContent=(e.title?e.title+" ":"")+e.name;li.append(a);return li;
  }));
});
"""


def _document(
    lang: str,
    title: str,
    description: str,
    here: str,
    dataset: str,
    trail: list[tuple[str, str]],
    body: str,
    data: dict[str, Any] | None = None,
) -> str:
    page = _page_of(here)
    root = "../" * page.count("/")
    md = posixpath.basename(here)
    crumbs = " › ".join(
        f'<a href="{html.escape(_relative(_page_of(p), page))}">{html.escape(t)}</a>' for p, t in trail
    )
    e = html.escape
    return (
        f'<!doctype html>\n<html lang="{e(lang)}">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{e(title)}</title>\n"
        + (f'<meta name="description" content="{e(description)}">\n' if description else "")
        + f'<link rel="alternate" type="text/markdown" href="{e(md)}">\n'
        + (f'<script type="application/ld+json">{_json_ld(data)}</script>\n' if data else "")
        + f"<style>{STYLE}</style>\n</head>\n<body>\n"
        f'<header><a class="home" href="{root}index.html">{e(dataset)}</a>'
        f'<input type="search" id="q" placeholder="Search" aria-label="Search" data-root="{root}">'
        '<ol id="results"></ol></header>\n'
        f"<nav>{crumbs}</nav>\n<main>\n{body}</main>\n"
        f'<footer><a href="{e(md)}">Markdown</a> · <a href="{root}{LLMS}">{LLMS}</a></footer>\n'
        f"<script>{SCRIPT}</script>\n</body>\n</html>\n"
    )


def _json_ld(data: dict[str, Any]) -> str:
    # "</script" would end the script element early, and "<!--" followed by "<script" would
    # keep the real end tag from ending it; JSON reads "\u003c" as "<".
    return json.dumps(data, ensure_ascii=False, indent=1).replace("<", "\\u003c")


def _work(kind: str, entry: dict[str, Any]) -> dict[str, Any]:
    named = {"name": entry.get("title") or entry["id"], "url": entry.get("url")}
    return {"@type": kind, **{k: v for k, v in named.items() if v}}


def _period(coverage: dict[str, Any]) -> str | None:
    start, end = coverage.get("start"), coverage.get("end")
    if start is None and end is None:
        return None
    return f"{'..' if start is None else start}/{'..' if end is None else end}"


def _download(entry: dict[str, Any]) -> dict[str, Any]:
    """A distribution as schema.org DataDownload."""
    named = {"name": entry.get("title"), "contentUrl": entry.get("url"), "encodingFormat": entry.get("format")}
    return {"@type": "DataDownload", **{k: v for k, v in named.items() if v}}


#: A contributor's first role among these decides the schema.org property; others are `contributor`.
ROLES = {"author": "creator", "originator": "creator", "publisher": "publisher"}


def dataset_ld(record: dict[str, Any]) -> dict[str, Any]:
    """The dataset as schema.org `Dataset`, from its record in one language."""
    people: dict[str, list[dict[str, Any]]] = {}
    for c in record.get("contributors") or []:
        role = next((ROLES[r] for r in c.get("roles") or [] if r in ROLES), "contributor")
        people.setdefault(role, []).append(_work("Organization", c))
    coverage = record.get("temporal_coverage")
    fields: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": _title(record, record["name"]),
        "alternateName": record.get("synonyms"),
        "description": record.get("description"),
        "keywords": record.get("topics"),
        "inLanguage": record.get("language"),
        "url": record.get("homepage"),
        "license": [_work("CreativeWork", x) for x in record.get("licenses") or []],
        "isBasedOn": [_work("CreativeWork", x) for x in record.get("sources") or []],
        "distribution": [_download(d) for d in record.get("distributions") or []],
        **people,
        "datePublished": record.get("issued"),
        "temporalCoverage": _period(coverage) if coverage else None,
        "spatialCoverage": record.get("spatial_coverage"),
    }
    return {k: v for k, v in fields.items() if v}


def _title(record: dict[str, Any], name: str) -> str:
    return str(record.get("title") or name)


def _summary(record: dict[str, Any]) -> str:
    return markdown._summary(record.get("description"))


def _words(*values: Any) -> str:
    flat = [", ".join(map(str, v)) if isinstance(v, list) else str(v) for v in values if v]
    return " ".join(flat)


def _search(d: Description, schemas: list[dict[str, Any]], docs: list[str]) -> list[dict[str, str]]:
    def entry(kind: str, name: str, record: dict[str, Any], path: str, *more: Any) -> dict[str, str]:
        text = _words(_summary(record), record.get("topics"), record.get("synonyms"), *more)
        return {"kind": kind, "name": name, "title": str(record.get("title") or ""), "text": text, "path": path}

    entries = [entry("dataset", d.dataset["name"], d.dataset, "index.html")]
    hidden_schemas = shape.hidden_schemas(schemas)
    entries += [
        entry("schema", s["name"], s, f"{s['name']}/index.html")
        for s in schemas
        if s["name"].lower() not in hidden_schemas
    ]
    for t in d.tables:
        if t.get("hidden") or t["schema"].lower() in hidden_schemas:
            continue
        key, page = f"{t['schema']}.{t['name']}", f"{t['schema']}/{t['name']}/index.html"
        entries.append(entry("table", key, t, page))
        entries += [
            entry("column", f"{key}.{c['name']}", c, f"{page}#column-{c['name']}", c.get("entity"))
            for c in t.get("columns") or []
        ]
    entries += [
        {"kind": "document", "name": p, "title": posixpath.basename(p), "text": "", "path": _page_of(p)} for p in docs
    ]
    return entries


def _llms(d: Description) -> str:
    record = d.dataset
    hidden = shape.hidden_schemas(d.schemas)
    facts = [f"- {label}: {markdown._value(record[k])}" for k, label in (("licenses", "Licenses"), ("sources", "Sources"))
             if record.get(k)]
    tables = [
        f"- [{t['schema']}.{t['name']}"
        + (f" {t['title']}" if t.get("title") else "")
        + f"]({markdown._target(posixpath.join(t['schema'], t['name'], README))})"
        + (f": {_summary(t)}" if t.get("description") else "")
        for t in d.tables
        if t["schema"].lower() not in hidden
    ]
    documents = [
        f"- [{posixpath.basename(p)}]({markdown._target(p)})"
        for p in record.get("documents") or []
        if posixpath.basename(p) != README
    ]
    lines = [
        f"# {_title(record, record['name'])}",
        *(["", f"> {_summary(record)}"] if record.get("description") else []),
        *(["", *facts] if facts else []),
        *(["", "## Tables", "", *tables] if tables else []),
        *(["", "## Documents", "", *documents] if documents else []),
    ]
    return "\n".join(lines) + "\n"


def render(d: Description) -> dict[str, bytes]:
    """Each file of the site by its path, in the dataset's `language`."""
    files = markdown.render(d)
    lang = d.dataset.get("language") or languages.UNDETERMINED
    flat = markdown._in(d, lang)
    pages = sorted(p for p in files if p.endswith(".md"))
    pages_set = set(pages)
    by_page: dict[str, list[str]] = {}
    for p in pages:
        by_page.setdefault(_page_of(p), []).append(p)
    same = sorted(" and ".join(ps) for ps in by_page.values() if len(ps) > 1)
    if same:
        raise SpecError(f"{'; '.join(same)} would have the same page; move or rename one")
    written = set(by_page) | {LLMS, SEARCH}
    clash = sorted(written & set(files))
    if clash:
        raise SpecError(f"{', '.join(clash)} in the dataset is at a path the site writes; move or rename it")

    dataset = _title(flat.dataset, flat.dataset["name"])
    declared = {s["name"]: s for s in flat.schemas}
    # A schema with tables but no record of its own still has a page, as in export --markdown.
    inferred = sorted({t["schema"] for t in flat.tables} - set(declared))
    schemas = {**declared, **{n: {"name": n} for n in inferred}}
    tables = {f"{t['schema']}/{t['name']}": t for t in flat.tables}
    home = [(README, dataset)]

    def about(path: str) -> tuple[str, str, list[tuple[str, str]]]:
        """The page's title, description and the trail from the dataset to it."""
        folder = posixpath.dirname(path)
        if path == README:
            return dataset, _summary(flat.dataset), []
        if posixpath.basename(path) == README and folder in tables:
            t, schema = tables[folder], folder.split("/")[0]
            up = [(f"{schema}/{README}", _title(schemas.get(schema, {}), schema))]
            return _title(t, f"{t['schema']}.{t['name']}"), _summary(t), home + up
        if posixpath.basename(path) == README and folder in schemas:
            return _title(schemas[folder], folder), _summary(schemas[folder]), home
        return posixpath.basename(path), "", home

    site = dict(files)
    for path in pages:
        title, description, trail = about(path)
        full = title if path == README else f"{title} – {dataset}"
        is_table = posixpath.basename(path) == README and posixpath.dirname(path) in tables
        body = _html(files[path].decode("utf-8"), path, pages_set, table=is_table)
        data = dataset_ld(flat.dataset) if path == README else None
        site[_page_of(path)] = _document(lang, full, description, path, dataset, trail, body, data).encode("utf-8")
    docs = [p for p in pages if posixpath.basename(p) != README]
    site[LLMS] = _llms(flat).encode("utf-8")
    site[SEARCH] = (json.dumps(_search(flat, list(schemas.values()), docs), ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    return site


def export(d: Description, out: Path, *, force: bool = False) -> list[str]:
    """Write :func:`render`'s files under ``out``. Refused when one is already there, unless ``force``."""
    return markdown.write(render(d), out, force=force)
