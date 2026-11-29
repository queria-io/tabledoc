"""tabledoc init: the files an author starts from, from the tables and views of a DuckLake catalog.

    tabledoc.yml                    $schema and name, when the root has none
    <schema>/<table>.tabledoc.yml   $schema and the columns by name, for each table and view
                                    (in a dbt project, <model>.tabledoc.yml beside the model's file)

Files already there are left as they are, so init writes only what is missing.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from . import dbt, schemas, tables
from .description import (
    DBTIGNORE,
    DBTIGNORED,
    DEFAULT_MANIFEST,
    dbtignored,
    model_folders,
    under_models,
)
from .dump import Source, dataset_name, render
from .load import ALIAS, attached
from .report import Report, SpecError
from .source import DATASET_FILE, DEFAULT_SCHEMA, TABLE_SUFFIX, Key, read_table_files


@dataclass(frozen=True)
class Start:
    #: The DuckLake catalog, such as fdl's working metadata.
    catalog: str
    #: The folder of tabledoc.yml.
    root: Path
    #: dbt's manifest.json; default target/manifest.json under the root.
    manifest: Path | None = None
    #: The dataset's name in tabledoc.yml.
    name: str | None = None
    #: The description's schema, whose tables are not described.
    schema: str = tables.SCHEMA


def _columns(catalog: str, schema: str) -> dict[Key, list[str]]:
    """The column names of each table and view of ``catalog``, but the description's, in order."""
    import duckdb

    try:
        with attached(catalog, None, read_only=True) as con:
            in_catalog, views, columns = tables.relations(con, ALIAS, schema)
    except duckdb.Error as exc:
        raise SpecError(f"cannot read {catalog}: {exc}") from exc
    return {key: list(columns.get(key, {})) for key in sorted(in_catalog | views)}


def _models(start: Start) -> dict[Key, str] | None:
    """The model file of each table dbt makes, by (schema, alias) in lower case; None outside a dbt project."""
    if not (start.root / "dbt_project.yml").is_file():
        return None
    path = start.manifest or start.root / DEFAULT_MANIFEST
    if not path.is_file():
        raise SpecError(f"{path} is not here; run dbt compile first, so init knows each model's file")
    return dbt.model_files(json.loads(path.read_text(encoding="utf-8")))


def _described(root: Path, models: dict[Key, str] | None) -> set[Key]:
    """The tables a table file under ``root`` describes already, wherever it is, in lower case."""
    by_file = {root / path: key for key, path in (models or {}).items()}
    return {(t.schema.lower(), t.name.lower()) for t in read_table_files(root, Report(), by_file)}


def table_path(key: Key, models: dict[Key, str] | None) -> str:
    """Where the table file of ``key`` goes: beside its model's file, else `<schema>/<table>.tabledoc.yml`."""
    schema, name = key
    model = (models or {}).get((schema.lower(), name.lower()))
    if model:
        return Path(model).with_suffix(TABLE_SUFFIX).as_posix()
    return f"{name}{TABLE_SUFFIX}" if schema == DEFAULT_SCHEMA else f"{schema}/{name}{TABLE_SUFFIX}"


def _dataset(start: Start) -> dict[str, str]:
    record = {"$schema": schemas.DATASET, "name": dataset_name(Source(start.catalog, name=start.name))}
    report = Report()
    schemas.check(record, schemas.DATASET, None, report)
    if report.failed:
        raise SpecError(f"{record['name']} cannot be the dataset's name; give one with --name")
    return record


def files(start: Start) -> dict[str, str]:
    """The text of each file init writes, by its path under the root: the ones not there yet."""
    models = _models(start)
    described = _described(start.root, models)
    found = {
        table_path(key, models): render({"$schema": schemas.TABLE, "columns": [{"name": c} for c in columns]})
        for key, columns in _columns(start.catalog, start.schema).items()
        if (key[0].lower(), key[1].lower()) not in described
    }
    if not (start.root / DATASET_FILE).is_file():
        found = {DATASET_FILE: render(_dataset(start)), **found}
    return {path: text for path, text in found.items() if not (start.root / path).exists()}


def init(start: Start) -> list[str]:
    """Write the files ``start`` is missing under its root; their paths, `.dbtignore` with them when it changed."""
    if ".fdl" in start.root.resolve().parts:
        raise SpecError(f"{start.root} is inside .fdl/, which only fdl writes; give a folder outside it")
    written = files(start)
    folders = model_folders(start.root)
    ignore = any(under_models(start.root / p, folders) for p in written) and not dbtignored(start.root)
    try:
        for path, text in written.items():
            target = start.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        if ignore:
            _add_line(start.root / DBTIGNORE, DBTIGNORED)
    except OSError as exc:
        raise SpecError(f"cannot write under {start.root}: {exc}") from exc
    return sorted([*written, *([DBTIGNORE] if ignore else [])])


def _add_line(path: Path, line: str) -> None:
    held = path.read_text(encoding="utf-8") if path.is_file() else ""
    path.write_text(held + ("" if held.endswith("\n") or not held else "\n") + line + "\n", encoding="utf-8")
