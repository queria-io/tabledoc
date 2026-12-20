from __future__ import annotations

import json

import pytest

from tabledoc import Options, read
from tabledoc.cli import main
from tabledoc.report import Report, SpecError
from tabledoc.site import render

DATASET = "$schema: https://tabledoc.queria.io/schemas/dataset/v1.json\n"
TABLE = "$schema: https://tabledoc.queria.io/schemas/table/v1.json\n"

FILES = {
    "tabledoc.yml": DATASET
    + "name: shop\ntitle: Shop\ndescription: Sales of a shop.\nlanguage: en\n"
    + "licenses: [{id: own, title: Own, url: https://example.com/by}]\n"
    + "schemas: [{name: sales, title: Sales}]\ndocuments: [docs/method.md]\n",
    "README.md": "See [the method](docs/method.md) and <b>bold</b>.\n",
    "docs/method.md": "# Method\n\nBack to [the orders](../sales/orders.md#x).\n",
    "sales/orders.tabledoc.yml": TABLE
    + "title: Orders\ndescription: One row is one order.\n"
    + "columns:\n  - {name: id, title: ID}\n  - {name: shop, entity: shop_id, synonyms: [store]}\n",
    "sales/orders.md": "How to read it.\n",
    "sales/shops.tabledoc.yml": TABLE + "title: Shops\ncolumns: [{name: code, entity: shop_id}]\n",
    "sales/daily.tabledoc.yml": TABLE + "hidden: true\nsql: select 1\n",
}


def site(write, files=FILES):
    report = Report()
    d = read(Options(write(files), with_source=False), report)
    assert not report.failed, report.render()
    return {p: c.decode() for p, c in render(d).items() if not p.endswith(".png")}


def test_a_page_next_to_each_markdown_file_with_llms_txt_and_the_index(write):
    assert sorted(site(write)) == [
        "README.md",
        "index.html",
        "llms.txt",
        "method.html",
        "method.md",
        "sales/README.md",
        "sales/daily/README.md",
        "sales/daily/index.html",
        "sales/index.html",
        "sales/orders/README.md",
        "sales/orders/index.html",
        "sales/shops/README.md",
        "sales/shops/index.html",
        "search.json",
    ]


def test_schema_hidden_excludes_its_tables_and_columns_from_search(write):
    pages = site(write, {
        **FILES,
        "tabledoc.yml": FILES["tabledoc.yml"].replace("name: sales, title: Sales", "name: sales, hidden: true"),
        "main/retail.tabledoc.yml": TABLE + "title: Retail\n",
    })
    names = [entry["name"] for entry in json.loads(pages["search.json"])]
    assert "sales" not in names
    assert not any(name.startswith("sales.") for name in names)
    assert "main.retail" in names
    for page in ("README.md", "index.html", "llms.txt"):
        assert "sales/orders/" not in pages[page]
        assert "main/retail/" in pages[page]
    assert "sales/orders/index.html" in pages


def test_table_page_has_its_markdown_anchors_joins_and_folded_sql(write):
    pages = site(write)
    orders = pages["sales/orders/index.html"]
    assert '<html lang="en">' in orders
    assert "<title>Orders – Shop</title>" in orders
    assert '<meta name="description" content="One row is one order.">' in orders
    assert '<link rel="alternate" type="text/markdown" href="README.md">' in orders
    assert '<a class="home" href="../../index.html">Shop</a>' in orders
    assert 'data-root="../../"' in orders
    assert '<nav><a href="../../index.html">Shop</a> › <a href="../index.html">Sales</a></nav>' in orders
    assert '<tr id="column-shop">' in orders
    # The column joins the other table with the same identifier, in the page and in its Markdown.
    assert 'identifier: shop_id (joins <a href="../shops/index.html"><code>sales.shops</code></a>)' in orders
    assert "identifier: shop_id (joins [`sales.shops`](../shops/README.md))" in pages["sales/orders/README.md"]
    assert "<details><summary>SQL</summary>\n<pre>" in pages["sales/daily/index.html"]


def test_links_to_markdown_point_at_pages_and_html_is_text(write):
    pages = site(write)
    home = pages["index.html"]
    assert '<a href="method.html">the method</a>' in home
    assert "&lt;b&gt;bold&lt;/b&gt;" in home
    assert '<a href="sales/orders/index.html#x">the orders</a>' in pages["method.html"]


def test_llms_txt_and_search(write):
    pages = site(write)
    assert pages["llms.txt"] == (
        "# Shop\n\n> Sales of a shop.\n\n- Licenses: [Own](https://example.com/by)\n\n## Tables\n\n"
        "- [sales.daily](sales/daily/README.md)\n"
        "- [sales.orders Orders](sales/orders/README.md): One row is one order.\n"
        "- [sales.shops Shops](sales/shops/README.md)\n\n"
        "## Documents\n\n- [method.md](method.md)\n"
    )
    entries = json.loads(pages["search.json"])
    names = [e["name"] for e in entries]
    assert names == ["shop", "sales", "sales.orders", "sales.orders.id", "sales.orders.shop", "sales.shops",
                     "sales.shops.code", "method.md"]
    shop = entries[4]
    assert shop == {"kind": "column", "name": "sales.orders.shop", "title": "", "text": "store shop_id",
                    "path": "sales/orders/index.html#column-shop"}


def test_a_dataset_file_at_a_path_the_site_writes_is_an_error(write):
    files = {**FILES, "llms.txt": "mine", "tabledoc.yml": FILES["tabledoc.yml"].replace(
        "documents: [docs/method.md]", "documents: [docs/method.md, llms.txt]")}
    with pytest.raises(SpecError, match="llms.txt"):
        site(write, files)


def test_export_site_writes_the_folder(write, tmp_path):
    out = tmp_path / "site"
    assert main(["export", "--root", str(write(FILES)), "--site", str(out)]) == 0
    assert (out / "sales" / "orders" / "index.html").is_file()
    assert (out / ".tabledoc-export").is_file()


def test_links_to_documents_with_spaces_or_non_ascii_names_point_at_pages(write):
    files = {
        **FILES,
        "tabledoc.yml": FILES["tabledoc.yml"].replace("documents: [docs/method.md]", "documents: [docs/手法.md]"),
        "README.md": "See [the method](docs/手法.md).\n",
        "docs/手法.md": "# Method\n",
    }
    home = site(write, files)["index.html"]
    assert '<a href="%E6%89%8B%E6%B3%95.html">the method</a>' in home


def test_two_markdown_files_with_the_same_page_are_an_error(write):
    files = {
        **FILES,
        "tabledoc.yml": FILES["tabledoc.yml"].replace("documents: [docs/method.md]", "documents: [docs/index.md]"),
        "docs/index.md": "# Index\n",
    }
    with pytest.raises(SpecError, match="same page"):
        site(write, files)


def test_a_schema_without_a_record_has_its_name_as_title_and_is_found(write):
    files = {**FILES, "tabledoc.yml": FILES["tabledoc.yml"].replace("schemas: [{name: sales, title: Sales}]\n", "")}
    pages = site(write, files)
    assert "<title>sales – Shop</title>" in pages["sales/index.html"]
    assert {"kind": "schema", "name": "sales", "title": "", "text": "", "path": "sales/index.html"} in json.loads(
        pages["search.json"]
    )


def test_only_a_table_page_folds_its_sql(write):
    files = {**FILES, "docs/method.md": "# Method\n\n## SQL\n\n```sql\nselect 2\n```\n"}
    assert "<details>" not in site(write, files)["method.html"]


def test_the_dataset_page_has_the_dataset_as_schema_org_json_ld(write):
    files = dict(FILES)
    files["tabledoc.yml"] = (
        DATASET
        + "name: shop\ntitle: Shop\ndescription: Sales of a shop. </script>\nlanguage: en\ntopics: [retail]\n"
        + "issued: 2026-01-01\ntemporal_coverage: {start: 2020}\nspatial_coverage: [JP]\n"
        + "licenses: [CC-BY-4.0]\nsources: [{id: pos, title: POS, url: https://example.com/pos}]\n"
        + "contributors: [{id: shop, title: The shop, roles: [publisher]}, {id: me, title: Me}, {id: lab, title: Lab, roles: [author]}]\n"
        + "distributions: [{id: csv, title: CSV, url: https://example.com/orders.csv, format: text/csv}]\n"
        + "schemas: [{name: sales, title: Sales}]\ndocuments: [docs/method.md]\n"
    )
    pages = site(write, files)
    index = pages["index.html"]
    start = index.index('<script type="application/ld+json">') + len('<script type="application/ld+json">')
    raw = index[start : index.index("</script>", start)]
    assert "<" not in raw
    ld = json.loads(raw)
    assert ld["@type"] == "Dataset"
    assert ld["name"] == "Shop"
    assert ld["description"] == "Sales of a shop. </script>"
    assert ld["keywords"] == ["retail"]
    assert ld["license"][0]["url"].startswith("https://creativecommons.org/")
    assert ld["isBasedOn"] == [{"@type": "CreativeWork", "name": "POS", "url": "https://example.com/pos"}]
    assert ld["publisher"] == [{"@type": "Organization", "name": "The shop"}]
    assert ld["contributor"] == [{"@type": "Organization", "name": "Me"}]
    assert ld["creator"] == [{"@type": "Organization", "name": "Lab"}]
    assert ld["distribution"] == [
        {"@type": "DataDownload", "name": "CSV", "contentUrl": "https://example.com/orders.csv", "encodingFormat": "text/csv"}
    ]
    assert "- Distributions: [CSV](https://example.com/orders.csv) (text/csv)" in pages["README.md"]
    assert ld["temporalCoverage"] == "2020/.."
    assert ld["spatialCoverage"] == ["JP"]
    assert "application/ld+json" not in pages["sales/orders/index.html"]
