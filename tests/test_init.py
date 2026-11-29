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
    written = init(Start(catalog, root, name="shop"))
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
    assert init(Start(catalog, root)) == ["notes.tabledoc.yml", "sales/recent.tabledoc.yml"]
    assert (root / "tabledoc.yml").read_text() == DATASET + "name: shop\ntitle: Shop\n"
    assert (root / "sales/orders.tabledoc.yml").read_text() == TABLE + "title: Orders\n"
    assert init(Start(catalog, root)) == []


def test_init_puts_a_table_file_beside_its_dbt_model(lake, write):
    catalog, _ = lake(LAKE)
    model = {
        "resource_type": "model",
        "name": "orders",
        "schema": "sales",
        "alias": "orders",
        "original_file_path": "models/sales/orders.sql",
        "config": {"materialized": "table", "enabled": True},
    }
    root = write(
        {
            "dbt_project.yml": "name: p\n",
            "models/sales/orders.sql": "select 1 as order_id",
            "target/manifest.json": json.dumps({"nodes": {"model.p.orders": model}}),
        }
    )
    written = init(Start(catalog, root, name="shop"))
    assert "models/sales/orders.tabledoc.yml" in written and "sales/orders.tabledoc.yml" not in written
    assert ".dbtignore" in written
    assert (root / ".dbtignore").read_text() == "*.tabledoc.yml\n"
    assert init(Start(catalog, root)) == []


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
