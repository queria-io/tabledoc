from __future__ import annotations

import json

import pytest

from tabledoc import Options, read
from tabledoc.cli import main
from tabledoc.init import Start, init
from tabledoc.report import Report, SpecError

DATASET = "$schema: https://tabledoc.queria.io/schemas/dataset/v1.json\n"
TABLE = "$schema: https://tabledoc.queria.io/schemas/table/v1.json\n"
LAKE = (
    "CREATE SCHEMA lake.sales;"
    "CREATE TABLE lake.sales.orders AS SELECT 1 AS order_id, 'x' AS city_code, DATE '2026-01-01' AS ordered_at;"
    "CREATE VIEW lake.sales.recent AS SELECT order_id FROM lake.sales.orders;"
    "CREATE TABLE lake.main.notes AS SELECT 'a' AS body;"
    "CREATE SCHEMA lake._tabledoc;"
    "CREATE TABLE lake._tabledoc.tables AS SELECT 'x' AS schema_name"
)


def test_init_writes_the_files_to_start_from(lake, tmp_path):
    catalog, _ = lake(LAKE)
    root = tmp_path / "shop"
    root.mkdir()
    written = init(Start(catalog, root, name="shop")).files
    assert written == ["notes.tabledoc.yml", "sales/orders.tabledoc.yml", "sales/recent.tabledoc.yml", "tabledoc.yml"]
    assert (root / "tabledoc.yml").read_text() == DATASET + "name: shop\n"
    assert (root / "sales/orders.tabledoc.yml").read_text() == (
        TABLE + "columns:\n- name: order_id\n- name: city_code\n- name: ordered_at\n"
    )
    report = Report()
    described = read(Options(root), report)
    assert not report.failed, report.render()
    assert [(t["schema"], t["name"]) for t in described.tables] == [("main", "notes"), ("sales", "orders"), ("sales", "recent")]


def test_init_leaves_the_files_there_and_tables_described_elsewhere(lake, write):
    catalog, _ = lake(LAKE)
    root = write(
        {
            "src/tabledoc.yml": DATASET + "name: shop\ntitle: Shop\n",
            "src/sales/orders.tabledoc.yml": TABLE + "title: Orders\n",
        }
    ) / "src"
    assert init(Start(catalog, root)).files == ["notes.tabledoc.yml", "sales/recent.tabledoc.yml"]
    assert (root / "tabledoc.yml").read_text() == DATASET + "name: shop\ntitle: Shop\n"
    assert (root / "sales/orders.tabledoc.yml").read_text() == TABLE + "title: Orders\n"
    assert init(Start(catalog, root)).files == []


def test_init_puts_a_table_file_beside_its_dbt_model(lake, write):
    catalog, _ = lake(LAKE)
    model = {
        "resource_type": "model",
        "name": "orders",
        "schema": "sales",
        "alias": "orders",
        "original_file_path": "models/sales/orders.sql",
        "package_name": "p",
        "config": {"materialized": "table", "enabled": True},
    }
    from_package = {**model, "name": "recent", "alias": "recent", "package_name": "other", "original_file_path": "models/recent.sql"}
    root = write(
        {
            "dbt_project.yml": "name: p\n",
            "models/sales/orders.sql": "select 1 as order_id",
            "target/manifest.json": json.dumps(
                {"metadata": {"project_name": "p"}, "nodes": {"model.p.orders": model, "model.other.recent": from_package}}
            ),
        }
    )
    written = init(Start(catalog, root, name="shop"))
    assert "models/sales/orders.tabledoc.yml" in written.files and "sales/orders.tabledoc.yml" not in written.files
    assert written.dbtignore
    assert "sales/recent.tabledoc.yml" in written.files
    assert (root / ".dbtignore").read_text() == "*.tabledoc.yml\n"
    assert init(Start(catalog, root)).files == []


def test_init_in_a_dbt_project_needs_the_manifest(lake, write):
    catalog, _ = lake(LAKE)
    root = write({"dbt_project.yml": "name: p\n"})
    with pytest.raises(SpecError, match="dbt compile"):
        init(Start(catalog, root, name="shop"))


def test_init_refuses_a_name_that_cannot_be_the_datasets(lake, tmp_path):
    catalog, _ = lake(LAKE)
    with pytest.raises(SpecError, match="--name"):
        init(Start(catalog, tmp_path, name="Not A Name"))


def test_init_from_the_command_line(lake, tmp_path, capsys):
    catalog, _ = lake(LAKE)
    root = tmp_path / "out"
    root.mkdir()
    assert main(["init", "--ducklake", catalog, "--root", str(root), "--name", "shop"]) == 0
    assert "wrote 4 files" in capsys.readouterr().err


def test_init_leaves_the_older_format_as_it_is(lake, write):
    catalog, _ = lake(LAKE)
    root = write(
        {
            "queria.yml": "$schema: https://queria.io/schemas/dataset/v1.json\nname: shop\n",
            "sales/orders.md": "---\n$schema: https://queria.io/schemas/table/v1.json\ntable: sales.orders\ntitle: Orders\n---\n",
        }
    )
    assert init(Start(catalog, root)).files == ["notes.tabledoc.yml", "sales/recent.tabledoc.yml"]


def test_init_refuses_two_tables_in_one_file(lake, write):
    catalog, _ = lake(LAKE)
    model = {
        "resource_type": "model",
        "name": "notes",
        "schema": "main",
        "alias": "notes",
        "original_file_path": "sales/orders.sql",
        "config": {"materialized": "table", "enabled": True},
    }
    root = write(
        {
            "dbt_project.yml": "name: p\n",
            "sales/orders.sql": "select 1",
            "target/manifest.json": json.dumps({"nodes": {"model.p.notes": model}}),
        }
    )
    with pytest.raises(SpecError, match="main.notes, sales.orders would all be described in sales/orders.tabledoc.yml"):
        init(Start(catalog, root, name="shop"))
    assert not (root / "tabledoc.yml").exists()


def test_init_refuses_a_folder_tabledoc_does_not_read(lake, tmp_path):
    catalog, _ = lake("CREATE SCHEMA lake.target; CREATE TABLE lake.target.t AS SELECT 1 AS x")
    with pytest.raises(SpecError, match="target/t.tabledoc.yml would be in a folder tabledoc does not read"):
        init(Start(catalog, tmp_path, name="shop"))


def test_init_needs_the_root(lake, tmp_path):
    catalog, _ = lake(LAKE)
    with pytest.raises(SpecError, match="not a folder"):
        init(Start(catalog, tmp_path / "missing", name="shop"))


def test_init_refuses_a_file_read_as_another_table(lake, write):
    catalog, _ = lake("CREATE SCHEMA lake.sales; CREATE TABLE lake.sales.orders AS SELECT 1 AS order_id")
    model = {
        "resource_type": "model",
        "name": "orders",
        "schema": "main",
        "alias": "notes",
        "package_name": "p",
        "original_file_path": "sales/orders.sql",
        "config": {"materialized": "table"},
    }
    root = write(
        {
            "dbt_project.yml": "name: p\n",
            "sales/orders.sql": "select 1",
            "target/manifest.json": json.dumps({"metadata": {"project_name": "p"}, "nodes": {"model.p.notes": model}}),
        }
    )
    with pytest.raises(SpecError, match="sales.orders in sales/orders.tabledoc.yml would be read as another table"):
        init(Start(catalog, root, name="shop"))
    assert not (root / "sales/orders.tabledoc.yml").exists()


def test_init_refuses_a_name_with_a_slash(lake, tmp_path):
    catalog, _ = lake('CREATE TABLE lake.main."a/b" AS SELECT 1 AS x; CREATE TABLE lake.main."/escaped" AS SELECT 1 AS y')
    with pytest.raises(SpecError, match="would be read as another table") as raised:
        init(Start(catalog, tmp_path, name="shop"))
    assert "main.a/b in a/b.tabledoc.yml" in str(raised.value) and "main./escaped in /escaped.tabledoc.yml" in str(raised.value)
    assert not (tmp_path / "a").exists() and not (tmp_path / "tabledoc.yml").exists()


def test_init_warns_of_a_file_there_for_another_table(lake, write, capsys):
    catalog, _ = lake("CREATE SCHEMA lake.sales; CREATE TABLE lake.sales.orders AS SELECT 1 AS order_id")
    root = write({"tabledoc.yml": DATASET + "name: shop\n", "sales/orders.tabledoc.yml": TABLE + "name: other\n"})
    written = init(Start(catalog, root))
    assert written.files == [] and written.left == {"sales/orders.tabledoc.yml": ("sales", "orders")}
    assert main(["init", "--ducklake", catalog, "--root", str(root)]) == 0
    assert "sales/orders.tabledoc.yml is already there and does not describe sales.orders" in capsys.readouterr().err
