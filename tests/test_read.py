from __future__ import annotations

import hashlib
import json
import subprocess

import pytest

from tabledoc import Options, read
from tabledoc.report import Report, SpecError
from tabledoc.schemas import DESCRIPTION, check

DATASET = "$schema: https://tabledoc.queria.io/schemas/dataset/v1.json\n"
TABLE = "$schema: https://tabledoc.queria.io/schemas/table/v1.json\n"


def run(root, **kwargs):
    report = Report()
    d = read(Options(root, with_source=False, **kwargs), report)
    document = {"dataset": d.dataset, "schemas": d.schemas, "tables": d.tables, "files": [f.entry() for f in d.files]}
    if not report.failed:
        # What tabledoc export --json writes holds to its schema, whatever was read.
        conforms(d.to_dict())
    return document, report


def conforms(record):
    checked = Report()
    check(record, DESCRIPTION, None, checked)
    assert not checked.failed, checked.render()


def codes(report):
    return sorted(f.code for f in report.findings)


def test_tables_by_place_with_guides_and_linked_files(write):
    root = write(
        {
            "tabledoc.yml": DATASET
            + "name: shop\ntitle: Shop\nlanguage: en\nissued: 2026-10-30\n"
            + "schemas: [{name: sales, documents: [docs/sales/README.md]}]\ndocuments: [docs/./method.md]\n"
            + "image: docs/chart.png\nsynonyms: [store]\nannotations: {other: {a: 1}}\n",
            "README.md": "See ![chart](docs/chart.png) and [site](https://example.com).\n",
            "docs/sales/README.md": "# Sales\n",
            "docs/method.md": "[back](../README.md)\n",
            "docs/chart.png": b"\x89PNG",
            "sales/orders.tabledoc.yml": TABLE
            + "title: Orders\ntitle_reading: オーダーズ\nhidden: true\nprimary_key: [id]\n"
            + "columns:\n  - {name: id}\n  - {name: shop, entity: shop_id}\n"
            + "  - {name: day, dimension: time, granularity: day}\n"
            + "metrics: [{name: total, agg: sum, expr: amount}]\n",
            "sales/orders.md": "Guide.\n",
            "things.tabledoc.yml": TABLE + "name: things\n",
            "other/thing.tabledoc.yml": TABLE,
            "models/schema.yml": "version: 2\nmodels: []\n",
        }
    )
    document, report = run(root)
    assert not report.failed, report.render()
    assert document["dataset"] == {
        "name": "shop",
        "title": {"en": "Shop"},
        "language": "en",
        "synonyms": {"en": ["store"]},
        "issued": "2026-10-30",
        "image": "docs/chart.png",
        "documents": ["README.md", "method.md"],
        "annotations": {"other": {"a": 1}},
    }
    assert document["schemas"] == [{"name": "sales", "documents": ["sales/README.md"]}]
    assert [(t["schema"], t["name"]) for t in document["tables"]] == [
        ("main", "things"),
        ("other", "thing"),
        ("sales", "orders"),
    ]
    orders = document["tables"][2]
    assert orders == {
        "schema": "sales",
        "name": "orders",
        "title": {"en": "Orders"},
        "title_reading": {"en": "オーダーズ"},
        "hidden": True,
        "primary_key": ["id"],
        "documents": ["sales/orders/README.md"],
        "columns": [
            {"name": "id"},
            {"name": "shop", "entity": "shop_id"},
            {"name": "day", "dimension": "time", "granularity": "day"},
        ],
        "metrics": [{"name": "total", "agg": "sum", "expr": "amount"}],
    }
    # Each document goes into the folder of what it is for; what they link to stays where it is.
    paths = [f["path"] for f in document["files"]]
    assert paths == ["README.md", "docs/chart.png", "method.md", "sales/README.md", "sales/orders/README.md"]
    d = read(Options(root, with_source=False), Report())
    method = next(f for f in d.files if f.path == "method.md")
    assert method.local == "docs/method.md"
    assert d.content(method) == b"[back](README.md)\n"
    assert method.sha256 == hashlib.sha256(b"[back](README.md)\n").hexdigest()
    png = next(f for f in document["files"] if f["path"] == "docs/chart.png")
    assert png == {
        "path": "docs/chart.png",
        "sha256": hashlib.sha256(b"\x89PNG").hexdigest(),
        "bytes": 4,
        "media_type": "image/png",
    }
    again, _ = run(root)
    assert json.dumps(again) == json.dumps(document)


@pytest.mark.parametrize(
    ("files", "code"),
    [
        ({"a/b/c.tabledoc.yml": TABLE}, "table-unplaced"),
        ({"s/a.yml": TABLE}, "table-misnamed"),
        ({"s/a.tabledoc.yml": TABLE + "name: b\n"}, "table-name"),
        ({"s/a.tabledoc.yml": TABLE + "table: s.a\n"}, "schema-violation"),
        ({"README.md": "[x](../outside.md)\n"}, "link-outside"),
        ({"README.md": "[x](missing.md)\n"}, "link-broken"),
        ({"s/a.tabledoc.yml": TABLE + "columns: [{name: a, dimension: wrong}]\n"}, "schema-violation"),
    ],
)
def test_findings(write, files, code):
    _, report = run(write({"tabledoc.yml": DATASET + "name: d\n", **files}))
    assert code in codes(report)


@pytest.mark.parametrize(
    "files",
    [
        {"README.md": "[settings](.env)\n", ".env": "A=1\n"},
        {"README.md": "[config](.git/config)\n", ".git/config": "[core]\n"},
        {"README.md": "![x](docs/.cache/x.png)\n", "docs/.cache/x.png": b"PNG"},
        {"tabledoc.yml": DATASET + "name: d\ndocuments: [.notes/a.md]\n", ".notes/a.md": "Notes\n"},
    ],
)
def test_hidden_files_are_not_sent(write, files):
    document, report = run(write({"tabledoc.yml": DATASET + "name: d\n", **files}))
    assert "file-hidden" in codes(report)
    assert not any(f["path"].startswith(".") or "/." in f["path"] for f in document["files"])


def test_a_link_to_a_hidden_file_is_refused(write):
    root = write({"tabledoc.yml": DATASET + "name: d\n", "README.md": "[x](docs/env.txt)\n", ".env": "A=1\n"})
    (root / "docs").mkdir()
    (root / "docs" / "env.txt").symlink_to(root / ".env")
    _, report = run(root)
    assert "file-hidden" in codes(report)


def test_a_file_git_ignores_gives_a_warning_beside_a_linked_folder(write):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "README.md": "[keys](keys.json) [guide](guides/a.md)\n",
            "keys.json": "{}\n",
            "shared/a.md": "# A\n",
            ".gitignore": "keys.json\n",
        }
    )
    (root / "guides").symlink_to(root / "shared")
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    _, report = run(root)
    assert [f.code for f in report.findings] == ["file-ignored"]


def test_a_file_git_ignores_gives_a_warning(write):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "README.md": "[keys](keys.json) [data](data.csv)\n",
            "keys.json": "{}\n",
            "data.csv": "a\n",
            ".gitignore": "keys.json\n",
        }
    )
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    document, report = run(root)
    assert [(f.code, f.level.name) for f in report.findings] == [("file-ignored", "WARNING")]
    assert "keys.json" in report.findings[0].message


def test_missing_docs_are_errors(write):
    _, report = run(write({"tabledoc.yml": DATASET + "name: d\ndocuments: [nothing.md]\n"}))
    assert codes(report) == ["file-missing"]


@pytest.mark.parametrize(
    "files",
    [
        {"tabledoc.yml": "$schema: https://tabledoc.queria.io/schemas/dataset/v9.json\nname: d\n"},
        {"tabledoc.yml": DATASET + "name: d\n", "s/a.tabledoc.yml": "$schema: https://tabledoc.queria.io/schemas/table/v9.json\n"},
        {},
    ],
)
def test_cannot_read(write, files):
    with pytest.raises(SpecError):
        run(write(files))


def model(name, schema="s", materialized="table", **node):
    return {
        f"model.p.{name}": {
            "resource_type": "model",
            "name": name,
            "schema": schema,
            "alias": name,
            "original_file_path": f"models/{name}.sql",
            "patch_path": "p://models/schema.yml",
            "config": {"materialized": materialized, "enabled": True, "meta": node.pop("meta", {})},
            "compiled_code": node.pop("sql", "select 1 as id from s.base"),
            "columns": node.pop("columns", {}),
            "description": node.pop("description", ""),
        }
    }


def manifest(**nodes):
    return json.dumps({"nodes": {k: v for n in nodes.values() for k, v in n.items()}, **MANIFEST_EXTRA})


MANIFEST_EXTRA = {
    "semantic_models": {"semantic_model.p.orders": {"name": "orders", "depends_on": {"nodes": ["model.p.orders"]}}},
    "metrics": {
        "metric.p.total": {
            "name": "total",
            "type": "simple",
            "description": "Sum",
            "type_params": {"expr": "amount", "metric_aggregation_params": {"semantic_model": "orders", "agg": "sum"}},
        }
    },
}


def test_dbt_models(write):
    nodes = manifest(
        orders=model(
            "orders",
            description="One row per order",
            meta={"title": "Orders", "primary_key": ["id"], "hidden": True},
            columns={
                "id": {"name": "id", "description": "", "meta": {}, "config": {"meta": {"title": "ID"}},
                       "entity": {"type": "primary", "name": "order", "description": "", "label": None, "config": {}},
                       "dimension": None, "granularity": None},
                "day": {"name": "day", "description": "Day", "dimension": "time", "granularity": "day"},
            },
        ),
        base=model("base", sql="select 1 as id"),
        hidden=model("hidden", materialized="ephemeral"),
        python=model("python", schema="py"),
    )
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "dbt_project.yml": "name: p\n",
            "target/manifest.json": nodes,
            "models/orders.md": "Guide\n",
            "py/python.tabledoc.yml": TABLE + "title: Made in Python\n",
        }
    )
    document, report = run(root)
    assert not report.failed, report.render()
    tables = {(t["schema"], t["name"]): t for t in document["tables"]}
    assert set(tables) == {("s", "orders"), ("s", "base"), ("py", "python")}
    assert tables[("s", "base")] == {
        "schema": "s",
        "name": "base",
        "materialized": "table",
        "sql": "select 1 as id",
        "depends_on": [],
        "source_path": "models/base.sql",
    }
    assert tables[("py", "python")]["title"] == {"und": "Made in Python"}
    assert tables[("py", "python")]["sql"] == "select 1 as id from s.base"
    assert tables[("s", "orders")] == {
        "schema": "s",
        "name": "orders",
        "title": {"und": "Orders"},
        "description": {"und": "One row per order"},
        "hidden": True,
        "primary_key": ["id"],
        "materialized": "table",
        "sql": "select 1 as id from s.base",
        "depends_on": ["s.base"],
        "source_path": "models/orders.sql",
        "documents": ["s/orders/README.md"],
        "columns": [
            {"name": "id", "title": {"und": "ID"}, "entity": "order"},
            {"name": "day", "description": {"und": "Day"}, "dimension": "time", "granularity": "day"},
        ],
        "metrics": [{"name": "total", "agg": "sum", "expr": "amount", "description": "Sum"}],
    }


def dbt_columns(**columns):
    return {name: {"name": name, **c} for name, c in columns.items()}


def test_a_table_file_beside_the_model_adds_what_dbt_does_not_say(write):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "dbt_project.yml": "name: p\n",
            ".dbtignore": "*.tabledoc.yml\n",
            "target/manifest.json": manifest(
                a=model(
                    "a",
                    description="from dbt",
                    columns=dbt_columns(id={"description": "", "constraints": [{"type": "primary_key"}]}),
                )
            ),
            "models/a.tabledoc.yml": TABLE + "title: A\ncolumns: [{name: id, title: ID}, {name: extra, title: X}]\n",
            "models/a.md": "Guide\n",
        }
    )
    document, report = run(root)
    assert not report.failed, report.render()
    a = document["tables"][0]
    assert (a["schema"], a["name"]) == ("s", "a")
    assert a["title"] == {"und": "A"}
    assert a["description"] == {"und": "from dbt"}
    assert a["primary_key"] == ["id"]
    assert a["documents"] == ["s/a/README.md"]
    assert a["columns"] == [{"name": "id", "title": {"und": "ID"}}, {"name": "extra", "title": {"und": "X"}}]


def test_a_table_file_beside_a_python_model(write):
    python_model = model("a")
    python_model["model.p.a"]["original_file_path"] = "models/a.py"
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "dbt_project.yml": "name: p\n",
            ".dbtignore": "*.tabledoc.yml\n",
            "target/manifest.json": manifest(a=python_model),
            "models/a.py": "def model(dbt, session): ...\n",
            "models/a.tabledoc.yml": TABLE + "title: A\n",
            "models/a.md": "Guide\n",
        }
    )
    document, report = run(root)
    assert not report.failed, report.render()
    a = document["tables"][0]
    assert (a["schema"], a["name"], a["title"]) == ("s", "a", {"und": "A"})
    assert a["documents"] == ["s/a/README.md"]


@pytest.mark.parametrize(
    ("files", "code"),
    [
        ({"models/a.tabledoc.yml": TABLE + "description: again\n"}, "described-twice"),
        ({"models/a.tabledoc.yml": TABLE + "columns: [{name: id, description: again}]\n"}, "described-twice"),
        ({"models/b.tabledoc.yml": TABLE, "models/b.sql": "select 1"}, "table-without-model"),
    ],
)
def test_a_key_is_written_in_one_place(write, files, code):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "dbt_project.yml": "name: p\n",
            ".dbtignore": "*.tabledoc.yml\n",
            "target/manifest.json": manifest(
                a=model("a", description="from dbt", columns=dbt_columns(id={"description": "ID"}))
            ),
            **files,
        }
    )
    _, report = run(root)
    assert codes(report) == [code]


def test_a_dbt_project_with_table_files_ignores_them_in_dbtignore(write):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "dbt_project.yml": "name: p\n",
            "target/manifest.json": manifest(a=model("a")),
            "models/a.tabledoc.yml": TABLE + "title: A\n",
        }
    )
    _, report = run(root)
    assert codes(report) == ["dbtignore"]


def test_dbt_without_a_manifest_is_a_warning(write):
    _, report = run(write({"tabledoc.yml": DATASET + "name: d\n", "dbt_project.yml": "name: p\n"}))
    assert codes(report) == ["manifest-missing"]


def test_documents_go_into_the_folder_of_what_they_are_for(write):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\nschemas: [{name: sales, documents: [sales/README.md, notes/codes.md]}]\n",
            "sales/README.md": "The schema. See [codes](../notes/codes.md).\n",
            "notes/codes.md": "Codes. ![map](map.png)\n",
            "notes/map.png": b"PNG",
            "sales/orders.tabledoc.yml": TABLE + "title: Orders\ndocuments: [notes/how.md]\n",
            "sales/orders.md": "The guide.\n",
            "notes/how.md": "How.\n",
        }
    )
    d = read(Options(root, with_source=False), report := Report())
    assert not report.failed, report.render()
    assert d.schemas == [{"name": "sales", "documents": ["sales/README.md", "sales/codes.md"]}]
    assert d.tables[0]["documents"] == ["sales/orders/README.md", "sales/orders/how.md"]
    assert [f.path for f in d.files] == [
        "notes/map.png",
        "sales/README.md",
        "sales/codes.md",
        "sales/orders/README.md",
        "sales/orders/how.md",
    ]
    by_path = {f.path: f for f in d.files}
    assert d.content(by_path["sales/README.md"]) == b"The schema. See [codes](codes.md).\n"
    assert d.content(by_path["sales/codes.md"]) == b"Codes. ![map](../notes/map.png)\n"


def test_two_files_at_one_path_is_an_error(write):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\ndocuments: [a/x.md, b/x.md]\n",
            "a/x.md": "A\n",
            "b/x.md": "B\n",
        }
    )
    _, report = run(root)
    assert codes(report) == ["file-clash"]


def test_one_file_for_two_paths_is_an_error(write):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "s/a.tabledoc.yml": TABLE + "title: A\ndocuments: [docs/method.md]\n",
            "s/b.tabledoc.yml": TABLE + "title: B\ndocuments: [docs/method.md]\n",
            "docs/method.md": "Method.\n",
        }
    )
    _, report = run(root)
    assert codes(report) == ["file-named-twice"]


def test_text_in_more_than_one_language(write):
    root = write(
        {
            "tabledoc.yml": DATASET
            + "name: shop\nlanguage: ja\ntitle: {ja: 店, en: Shop}\ndescription: 店の注文\n"
            + "topics: {ja: [小売], en: [retail]}\nsources: [{id: s, title: 出典, url: https://x.example}]\n",
            "sales/orders.tabledoc.yml": TABLE + "columns: [{name: id, title: {en: Order ID}}]\n",
        }
    )
    document, report = run(root)
    assert not report.failed, report.render()
    dataset = document["dataset"]
    assert dataset["title"] == {"ja": "店", "en": "Shop"}
    assert dataset["description"] == {"ja": "店の注文"}
    assert dataset["topics"] == {"ja": ["小売"], "en": ["retail"]}
    assert dataset["sources"] == [{"id": "s", "title": "出典", "url": "https://x.example"}]
    assert document["tables"][0]["columns"] == [{"name": "id", "title": {"en": "Order ID"}}]


def test_a_language_tag_is_checked(write):
    root = write({"tabledoc.yml": DATASET + "name: shop\ntitle: {'not a tag': x}\n"})
    _, report = run(root)
    assert [f.code for f in report.findings] == ["schema-violation"]


def test_a_map_with_no_text_is_an_error(write):
    root = write({"tabledoc.yml": DATASET + "name: shop\ntitle: {ja: ''}\ntopics: {ja: []}\n"})
    _, report = run(root)
    assert [f.code for f in report.findings] == ["schema-violation", "schema-violation"]


def test_an_empty_title_is_an_error(write):
    root = write({"tabledoc.yml": DATASET + "name: shop\ntitle: ''\n"})
    _, report = run(root)
    assert [f.code for f in report.findings] == ["schema-violation"]


def test_a_readme_no_longer_found_by_itself_is_a_warning(write):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "sales/README.md": "The schema.\n",
            "sales/orders.tabledoc.yml": TABLE,
            "sales/orders/README.md": "The guide.\n",
        }
    )
    _, report = run(root)
    assert codes(report) == ["unlisted-readme", "unlisted-readme"]


def test_a_source_without_an_id_is_a_finding_not_a_crash(write):
    root = write({"tabledoc.yml": DATASET + "name: d\ntitle: D\nsources: [{title: Site, url: https://site.example}]\n"})
    _, report = run(root)
    assert report.failed


def test_a_license_tabledoc_knows_is_filled_in_from_its_id(write):
    document, report = run(
        write({"tabledoc.yml": DATASET + "name: d\nlicenses: [JP-PDL-1.0, {id: CC-BY-4.0, url: https://example.com}]\n"})
    )
    pdl, by = document["dataset"]["licenses"]
    assert pdl["title"] == "公共データ利用規約（第1.0版）" and pdl["commercial_use"] is True
    assert by["url"] == "https://creativecommons.org/licenses/by/4.0/"
    assert codes(report) == ["known-license"]


def test_a_link_in_angle_brackets_may_hold_spaces(write):
    files = {
        "tabledoc.yml": "$schema: https://tabledoc.queria.io/schemas/dataset/v1.json\nname: shop\n"
        + "documents: [guide.md]\n",
        "guide.md": "See [the notes](<docs/my notes.md#top>) and ![a](<img/a b.png>).\n",
        "docs/my notes.md": "# Notes\n",
        "img/a b.png": b"\x89PNG",
    }
    report = Report()
    d = read(Options(write(files), with_source=False), report)
    assert not report.failed and not report.findings, report.render()
    assert {f.path for f in d.files} == {"guide.md", "docs/my notes.md", "img/a b.png"}


def test_an_entity_tabledoc_does_not_know_is_noted(write):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "t.tabledoc.yml": TABLE + "columns: [{name: a, entity: city}, {name: b, entity: shop_id}]\n",
        }
    )
    _, report = run(root)
    assert [(f.code, f.level.value) for f in report.findings] == [("unknown-entity", "info")]
    assert "main.t.b: entity shop_id" in report.findings[0].message


def test_an_entity_that_is_not_text_is_a_schema_error(write):
    root = write({"tabledoc.yml": DATASET + "name: d\n", "t.tabledoc.yml": TABLE + "columns: [{name: a, entity: [x, y]}]\n"})
    _, report = run(root)
    assert report.failed


def test_a_distribution_without_an_id_is_a_schema_error(write):
    _, report = run(write({"tabledoc.yml": DATASET + "name: d\ndistributions: [a, {url: https://x/1}]\n"}))
    assert report.failed
    assert "defined-twice" not in codes(report)


def test_two_distributions_with_one_id_are_an_error(write):
    _, report = run(
        write({"tabledoc.yml": DATASET + "name: d\ndistributions: [{id: a, url: https://x/1}, {id: a, url: https://x/2}]\n"})
    )
    assert codes(report) == ["defined-twice"]


def test_the_identifiers_page_has_every_code_system_tabledoc_knows():
    from pathlib import Path

    from tabledoc import entities

    docs = Path(__file__).parent.parent / "docs"
    for page in (docs / "spec" / "(format)" / "identifiers.md", docs / "ja" / "spec" / "(format)" / "identifiers.md"):
        headings = [line[3:] for line in page.read_text(encoding="utf-8").splitlines() if line.startswith("## ")]
        assert headings == list(entities.KNOWN), page


@pytest.mark.parametrize("issued", ["2026/12/01", "'2026-02-30'", "2026-02-30", "'20261201'"])
def test_issued_that_is_not_a_date_is_a_schema_error(write, issued):
    _, report = run(write({"tabledoc.yml": DATASET + f"name: d\nissued: {issued}\n"}))
    assert codes(report) == ["schema-violation"]
    assert report.findings[0].message.startswith("issued:")


@pytest.mark.parametrize(
    "written",
    ["columns: [{name: d, dimension: time, granularity: fortnight}]\n", "metrics: [{name: m, agg: median_ish, expr: x}]\n"],
)
def test_granularity_and_agg_come_from_a_fixed_set(write, written):
    _, report = run(write({"tabledoc.yml": DATASET + "name: d\n", "t.tabledoc.yml": TABLE + written}))
    assert codes(report) == ["schema-violation"]


def test_a_primary_key_column_not_among_the_columns_is_a_warning(write):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "t.tabledoc.yml": TABLE + "primary_key: [id, dya]\ncolumns: [{name: id}, {name: day}]\n",
            "u.tabledoc.yml": TABLE + "primary_key: [id]\n",
        }
    )
    _, report = run(root)
    assert [(f.code, f.level.value) for f in report.findings] == [("key-not-listed", "warning")]
    assert "main.t: primary key column dya" in report.findings[0].message


def test_a_date_off_the_calendar_in_a_yaml_file_is_read_as_text_not_a_crash(write):
    root = write(
        {
            "tabledoc.yml": DATASET + "name: d\n",
            "t.tabledoc.yml": TABLE + "temporal_coverage: {start: 2026-02-30}\n",
            "models/other.yml": "version: 2\nwhen: 2026-13-01\n",
        }
    )
    document, report = run(root)
    assert not report.failed, report.render()
    assert document["tables"][0]["temporal_coverage"] == {"start": "2026-02-30"}


@pytest.mark.parametrize("area", ["JP", "JP-13", "US-CA", "131016", "001", "003", "150", "419", "EU"])
def test_an_area_is_a_country_a_subdivision_a_japanese_municipality_or_a_region(write, area):
    document, report = run(write({"tabledoc.yml": DATASET + f"name: d\nspatial_coverage: ['{area}']\n"}))
    assert not report.failed, report.render()
    assert document["dataset"]["spatial_coverage"] == [area]


@pytest.mark.parametrize("area", ["jp", "JPN", "JP-", "JP-1234", "13101", "Tokyo", "392", "199", "1"])
def test_an_area_in_another_form_is_a_schema_error(write, area):
    _, report = run(write({"tabledoc.yml": DATASET + f"name: d\nspatial_coverage: ['{area}']\n"}))
    assert codes(report) == ["schema-violation"]


@pytest.mark.parametrize("period", ["{start: 2020}", "{start: '2020', end: '2024-03'}", "{start: '2020-04-01', end: null}"])
def test_a_period_is_a_year_a_month_or_a_day(write, period):
    _, report = run(write({"tabledoc.yml": DATASET + f"name: d\ntemporal_coverage: {period}\n"}))
    assert not report.failed, report.render()


@pytest.mark.parametrize("period", ["{start: FY2020}", "{start: '2020/04'}", "{start: '2020-13'}", "{start: 20}"])
def test_a_period_in_another_form_is_a_schema_error(write, period):
    _, report = run(write({"tabledoc.yml": DATASET + f"name: d\ntemporal_coverage: {period}\n"}))
    assert codes(report) == ["schema-violation"]


def test_a_role_outside_iso_19115_is_a_schema_error(write):
    contributors = "contributors: [{id: me, roles: [rightsHolder]}, {id: you, roles: [maker]}]\n"
    _, report = run(write({"tabledoc.yml": DATASET + "name: d\n" + contributors}))
    assert codes(report) == ["schema-violation"]


@pytest.mark.parametrize(
    ("path", "url"),
    [
        ("ducklake:https://data.example/boj/versions/v1/metadata.db", "https://data.example/boj/"),
        ("ducklake:https://data.example/boj/metadata.db", "https://data.example/boj/"),
        ("ducklake:https://lake.example/catalog.ducklake", "https://lake.example/catalog.ducklake"),
        ("ducklake:postgres:dbname=lake", None),
        ("ducklake:local.ducklake", None),
        ("ducklake:https://bot:secret@data.example/boj/metadata.db", "https://data.example/boj/"),
        ("ducklake:https://data.example/boj/versions/v1/metadata.db?token=secret", "https://data.example/boj/"),
        ("ducklake:https://lake.example/catalog.ducklake?sig=secret#part", "https://lake.example/catalog.ducklake"),
        ("ducklake:https://{{ env_var('USER') }}:{{ env_var('PASS') }}@data.example/boj/metadata.db", "https://data.example/boj/"),
    ],
)
def test_another_dataset_is_named_by_the_url_of_its_catalog(path, url):
    from tabledoc import dbt

    profiles = {"p": {"target": "t", "outputs": {"t": {"attach": [{"alias": "other", "path": path}]}}}}
    env = {"USER": "bot", "PASS": "secret"}
    assert dbt.dependencies(profiles, env) == ({"other": url} if url else {})


def test_a_distribution_says_which_tables_it_holds(write):
    from tabledoc import tables

    root = write(
        {
            "tabledoc.yml": DATASET
            + "name: d\ndistributions: [{id: all, url: https://x/all.zip, tables: [s.a, s.b]}, {id: one, url: https://x/a.csv}]\n",
            "s/a.tabledoc.yml": TABLE + "title: A\n",
            "s/b.tabledoc.yml": TABLE + "title: B\n",
        }
    )
    report = Report()
    d = read(Options(root, with_source=False), report)
    assert not report.findings, report.render()
    assert d.dataset["distributions"][0]["tables"] == ["s.a", "s.b"]
    found = tables.rows(d)
    assert found["distribution_tables"] == [
        {"distribution_id": "all", "schema_name": "s", "table_name": "a", "position": 0},
        {"distribution_id": "all", "schema_name": "s", "table_name": "b", "position": 1},
    ]
    assert tables.dangling(found) == []


def test_a_distribution_of_a_table_not_described_is_a_warning(write):
    root = write({"tabledoc.yml": DATASET + "name: d\ndistributions: [{id: all, url: https://x/a, tables: [s.nope]}]\n"})
    _, report = run(root)
    assert [(f.code, f.level.value) for f in report.findings] == [("distribution-table", "warning")]


def test_a_distribution_table_is_named_schema_dot_table(write):
    _, report = run(write({"tabledoc.yml": DATASET + "name: d\ndistributions: [{id: all, url: https://x/a, tables: [nope]}]\n"}))
    assert "schema-violation" in codes(report)
