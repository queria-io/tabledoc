"""Declare to FDL what it reads of the tables: primary keys, asset columns and dependencies.

When the catalog is FDL's working metadata (`fdl clone` made it), `tabledoc load` runs `fdl table`
and `fdl dependency add` (fdl-cli 0.44 or later) for what the description says:

- each described table's `primary_key` (a view has none)
- each described table's asset columns, when its columns say `asset` (a view has none)
- no profile for a table whose `hidden` is true, and a profile again for a
  described one that is not hidden
- the other datasets the SQL reads (dbt's profiles.yml), as dependencies
- the description's own tables: their primary keys, `files.sha256` as an asset
  column, and no profile

Only what differs from `fdl table --json` and `fdl dependency list --json` is run. What the description does not
say is left as FDL has it.
"""

from __future__ import annotations

import json
from typing import Any

from . import fdl_state, tables
from .description import Description
from .report import SpecError


def wanted(
    description: Description,
    schema: str,
    hidden: set[str] | frozenset[str] = frozenset(),
    views: set[str] | frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """What the description declares, in the shape of `fdl table --json` with the dependencies of
    `fdl dependency list --json`, and
    `profiled`: the described tables that are not hidden, which get a profile.

    ``hidden`` are the tables and views (`schema.name`) whose `hidden` is true;
    ``views`` are the catalog's views, which take no primary key and no asset column.
    """
    primary_keys: dict[str, list[str]] = {}
    assets: dict[str, list[str]] = {}
    profiled: list[str] = []
    for table in description.tables:
        name = f"{table['schema']}.{table['name']}"
        if name not in hidden:
            profiled.append(name)
        if name in views:
            continue
        if table.get("primary_key"):
            primary_keys[name] = list(table["primary_key"])
        columns = table.get("columns") or []
        if any("asset" in c for c in columns):
            assets[name] = [c["name"] for c in columns if c.get("asset") is True]
    for own, (_, key) in tables.TABLES.items():
        primary_keys[f"{schema}.{own}"] = list(key)
    assets.update({f"{schema}.{own}": list(cols) for own, cols in tables.ASSETS.items()})
    unprofiled = sorted({*hidden, *(f"{schema}.{own}" for own in tables.TABLES)})
    return {
        "primary_keys": primary_keys,
        "assets": assets,
        "unprofiled": unprofiled,
        "profiled": sorted(profiled),
        # FDL depends on datasets it publishes, named by the dataset's URL (ending in /),
        # not on another kind of catalog.
        "dependencies": {a: e for a, e in (description.dependencies or {}).items() if e["url"].endswith("/")},
    }


def commands(have: dict[str, Any], want: dict[str, Any], working: str) -> list[list[str]]:
    """The fdl arguments that make ``have`` say ``want`` of the working metadata ``working``."""
    out: list[list[str]] = []
    for kind, option in (("primary_keys", "primary-key"), ("assets", "assets")):
        held = have.get(kind) or {}
        out += [
            ["table", working, name, *(a for c in cols for a in (f"--{option}", c))] if cols
            else ["table", working, name, f"--no-{option}"]
            for name, cols in want[kind].items()
            if (held.get(name) or []) != cols
        ]
    quiet = set(have.get("unprofiled") or [])
    out += [["table", working, name, "--no-profile"] for name in want.get("unprofiled") or [] if name not in quiet]
    out += [["table", working, name, "--profile"] for name in want.get("profiled") or [] if name in quiet]
    held = have.get("dependencies") or {}
    out += [
        ["dependency", "add", working, alias, entry["url"]]
        for alias, entry in want["dependencies"].items()
        if (held.get(alias) or {}).get("url") != entry["url"]
    ]
    return out


def _json(run: fdl_state.Run, args: list[str]) -> dict[str, Any]:
    try:
        printed = run(args)
    except SpecError as exc:
        # fdl-cli 0.43 and earlier have `fdl declare`, not `fdl table` and `fdl dependency`
        raise SpecError(f"{exc} (tabledoc needs fdl-cli 0.44 or later)") from exc
    try:
        found = json.loads(printed)
    except ValueError as exc:
        raise SpecError(f"fdl {args[0]} printed what is not JSON: {exc}") from exc
    if not isinstance(found, dict):
        raise SpecError(f"fdl {args[0]} printed JSON that is not an object")
    return found


def declare(
    catalog: str,
    description: Description,
    schema: str,
    run: fdl_state.Run | None = None,
    *,
    hidden: set[str] | frozenset[str] = frozenset(),
    views: set[str] | frozenset[str] = frozenset(),
) -> list[list[str]]:
    """Run `fdl table` and `fdl dependency add` for what differs, when ``catalog`` is fdl's
    working metadata. Gives the fdl arguments run.
    """
    path = fdl_state.working(catalog)
    if path is None:
        return []
    run = run or fdl_state.call
    have = {
        **_json(run, ["table", str(path), "--json"]),
        "dependencies": _json(run, ["dependency", "list", str(path), "--json"]),
    }
    todo = commands(have, wanted(description, schema, hidden, views), str(path))
    for args in todo:
        run(args)
    return todo
