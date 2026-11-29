"""tabledoc init: the files an author starts from, from the tables and views of a DuckLake catalog.

    tabledoc.yml                    $schema and name, when the root has none
    <schema>/<table>.tabledoc.yml   $schema and the columns by name, for each table and view
                                    (in a dbt project, <model>.tabledoc.yml beside the model's file)

Files already there are left as they are, so init writes only what is missing.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import NamedTuple

from . import dbt, legacy, schemas, tables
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
from .source import (
    DATASET_FILE,
    DEFAULT_SCHEMA,
    EXPORT_MARK,
    IGNORED_DIRS,
    MODEL_SUFFIXES,
    TABLE_SUFFIX,
    Key,
    read_legacy_tables,
    read_table_files,
    stem,
)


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
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SpecError(f"cannot read {path}: {exc}") from exc
    return dbt.model_files(manifest)


def _described(root: Path, models: dict[Key, str] | None) -> set[Key]:
    """The tables a table file under ``root`` (or the older format's Markdown) describes already, in lower case."""
    by_file = {root / path: key for key, path in (models or {}).items()}
    report = Report()
    found = [*read_table_files(root, report, by_file), *read_legacy_tables(root, report)]
    return {(t.schema.lower(), t.name.lower()) for t in found}


def table_path(key: Key, models: dict[Key, str] | None) -> str:
    """Where the table file of ``key`` goes: beside its model's file, else `<schema>/<table>.tabledoc.yml`."""
    schema, name = key
    model = (models or {}).get((schema.lower(), name.lower()))
    if model:
        return Path(model).with_suffix(TABLE_SUFFIX).as_posix()
    return f"{name}{TABLE_SUFFIX}" if schema == DEFAULT_SCHEMA else f"{schema}/{name}{TABLE_SUFFIX}"


def _misplaced(root: Path, key: Key, path: str, models: dict[Key, str] | None) -> bool:
    """Whether the reader would not take the table file at ``path`` for ``key``: a name with `/` in it
    puts the file at another table's place (or outside the root), and a model's file beside it makes it that model's."""
    if (models or {}).get((key[0].lower(), key[1].lower())):
        return False
    folders = PurePosixPath(path).parts[:-1]
    schema = DEFAULT_SCHEMA if not folders else folders[0] if len(folders) == 1 else None
    if (schema, stem(Path(path))) != key:
        return True
    target = root / path
    return models is not None and any(target.with_name(stem(target) + suffix).is_file() for suffix in MODEL_SUFFIXES)


def _unread(root: Path, path: str) -> bool:
    """Whether the reader skips the folder of ``path``: a hidden folder, one of `IGNORED_DIRS`, or an export."""
    folders = PurePosixPath(path).parts[:-1]
    return any(f in IGNORED_DIRS or f.startswith(".") for f in folders) or any(
        (root.joinpath(*folders[: i + 1]) / EXPORT_MARK).is_file() for i in range(len(folders))
    )


def _dataset(start: Start) -> dict[str, str]:
    record = {"$schema": schemas.DATASET, "name": dataset_name(Source(start.catalog, name=start.name))}
    report = Report()
    schemas.check(record, schemas.DATASET, None, report)
    if report.failed:
        raise SpecError(f"{record['name']} cannot be the dataset's name; give one with --name")
    return record


def files(start: Start) -> dict[str, str]:
    """The text of each file init writes, by its path under the root: the ones not there yet.

    Refused when two tables would get the same file, or a table's file would be where it is not read
    or would be read as another table's."""
    return _plan(start)[0]


def _plan(start: Start) -> tuple[dict[str, str], dict[str, Key]]:
    """(the files init writes, the files already there that do not describe the table they would be for)."""
    models = _models(start)
    described = _described(start.root, models)
    columns = {
        key: names
        for key, names in _columns(start.catalog, start.schema).items()
        if (key[0].lower(), key[1].lower()) not in described
    }
    paths = {key: table_path(key, models) for key in columns}
    by_path: dict[str, list[Key]] = {}
    for key, path in paths.items():
        by_path.setdefault(path, []).append(key)
    shared = {path: keys for path, keys in by_path.items() if len(keys) > 1}
    if shared:
        raise SpecError("; ".join(f"{', '.join('.'.join(k) for k in keys)} would all be described in {path}" for path, keys in shared.items()))
    misplaced = sorted(f"{'.'.join(key)} in {path}" for key, path in paths.items() if _misplaced(start.root, key, path, models))
    if misplaced:
        raise SpecError(
            f"{', '.join(misplaced)} would be read as another table (a model's file is beside it, or the name has a / in it); "
            "describe those tables by hand"
        )
    unread = sorted(path for path in paths.values() if _unread(start.root, path))
    if unread:
        raise SpecError(f"{', '.join(unread)} would be in a folder tabledoc does not read; describe those tables by hand")
    found = {
        paths[key]: render({"$schema": schemas.TABLE, "columns": [{"name": c} for c in names]})
        for key, names in columns.items()
    }
    if not any((start.root / f).is_file() for f in (DATASET_FILE, legacy.DATASET_FILE)):
        found = {DATASET_FILE: render(_dataset(start)), **found}
    left = {path: key for key, path in paths.items() if (start.root / path).exists()}
    return {path: text for path, text in found.items() if not (start.root / path).exists()}, left


class Written(NamedTuple):
    #: The files init wrote, by their paths under the root.
    files: list[str]
    #: Whether init added the table files to `.dbtignore`.
    dbtignore: bool
    #: The files already there that do not describe the table they would be for, by path: left as they are.
    left: dict[str, Key]


def init(start: Start) -> Written:
    """Write the files ``start`` is missing under its root."""
    if not start.root.is_dir():
        raise SpecError(f"{start.root} is not a folder; make it first")
    if ".fdl" in start.root.resolve().parts:
        raise SpecError(f"{start.root} is inside .fdl/, which only fdl writes; give a folder outside it")
    written, left = _plan(start)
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
    return Written(sorted(written), ignore, dict(sorted(left.items())))


def _add_line(path: Path, line: str) -> None:
    held = path.read_text(encoding="utf-8") if path.is_file() else ""
    path.write_text(held + ("" if held.endswith("\n") or not held else "\n") + line + "\n", encoding="utf-8")
