from __future__ import annotations

import json
import subprocess

from tabledoc import Options, read
from tabledoc.cli import main
from tabledoc.report import Report
from tabledoc.schemas import DESCRIPTION, check

DATASET = "$schema: https://tabledoc.queria.io/schemas/dataset/v1.json\n"
TABLE = "$schema: https://tabledoc.queria.io/schemas/table/v1.json\n"

FILES = {
    "tabledoc.yml": DATASET
    + "name: shop\ntitle: Shop\nlanguage: en\nlicenses: [CC-BY-4.0]\n"
    + "sources: [{id: site, title: Site, url: https://example.com}]\n",
    "README.md": "# Shop\n",
    "sales/orders.tabledoc.yml": TABLE
    + "title: {en: Orders, ja: 注文}\nprimary_key: [id]\nsources: [site]\n"
    + "columns:\n  - {name: id, entity: order}\n  - {name: day, dimension: time, granularity: day}\n",
}


def test_writes_the_description_as_tabledoc_reads_it(write, tmp_path):
    root = write(FILES)
    out = tmp_path / "out" / "description.json"
    assert main(["export", "--root", str(root), "--json", str(out), "--no-source"]) == 0
    written = json.loads(out.read_text(encoding="utf-8"))
    d = read(Options(root, with_source=False), Report())
    assert written == d.to_dict()
    assert list(written) == ["$schema", "dataset", "schemas", "tables", "files"]
    assert written["$schema"] == DESCRIPTION
    assert written["dataset"]["title"] == {"en": "Shop"}
    assert written["dataset"]["licenses"][0]["id"] == "CC-BY-4.0"
    assert "title" in written["dataset"]["licenses"][0]
    orders = written["tables"][0]
    assert orders["title"] == {"en": "Orders", "ja": "注文"}
    assert orders["sources"] == [{"id": "site", "title": "Site", "url": "https://example.com"}]
    assert written["files"] == [{"path": "README.md", "sha256": written["files"][0]["sha256"], "bytes": 7, "media_type": "text/markdown"}]
    checked = Report()
    check(written, DESCRIPTION, None, checked)
    assert not checked.failed, checked.render()


def test_the_same_files_give_the_same_bytes(write, tmp_path):
    root = write(FILES)
    first, second = tmp_path / "a.json", tmp_path / "b.json"
    assert main(["export", "--root", str(root), "--json", str(first), "--no-source"]) == 0
    assert main(["export", "--root", str(root), "--json", str(second), "--no-source"]) == 0
    assert first.read_bytes() == second.read_bytes()


def test_writes_to_standard_output(write, capsysbinary):
    root = write(FILES)
    assert main(["export", "--root", str(root), "--json", "-", "--no-source"]) == 0
    assert json.loads(capsysbinary.readouterr().out)["dataset"]["name"] == "shop"


def test_says_where_it_came_from_in_git(write, tmp_path):
    root = write(FILES)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x"], check=True
    )
    out = tmp_path / "d.json"
    assert main(["export", "--root", str(root), "--json", str(out)]) == 0
    written = json.loads(out.read_text(encoding="utf-8"))
    assert written["source"]["path"] == ""
    assert len(written["source"]["commit"]) == 40


def test_refuses_a_file_already_there_without_force(write, tmp_path):
    root = write(FILES)
    out = tmp_path / "d.json"
    out.write_text("{}", encoding="utf-8")
    assert main(["export", "--root", str(root), "--json", str(out), "--no-source"]) == 2
    assert out.read_text(encoding="utf-8") == "{}"
    assert main(["export", "--root", str(root), "--json", str(out), "--no-source", "--force"]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["dataset"]["name"] == "shop"


def test_writes_nothing_when_the_files_have_errors(write, tmp_path):
    root = write({**FILES, "sales/orders.tabledoc.yml": TABLE + "sources: [nowhere]\n"})
    out = tmp_path / "d.json"
    assert main(["export", "--root", str(root), "--json", str(out), "--no-source"]) == 1
    assert not out.exists()
