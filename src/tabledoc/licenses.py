"""The licenses tabledoc knows by id: SPDX identifiers and the terms of use that have none.

A license written by such an id is filled in from `licenses.json`, so every catalog holds
the same title, URL and terms for it and a description cannot restate them differently.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

#: id -> {id, url, title, commercial_use, share_alike, attribution_required}; the title is
#: in the language the license is published in.
KNOWN: dict[str, dict[str, Any]] = {
    id_: {"id": id_, **entry}
    for id_, entry in json.loads((Path(__file__).parent / "licenses.json").read_text(encoding="utf-8")).items()
}


def known(entry: dict[str, Any]) -> dict[str, Any] | None:
    """The known license ``entry`` names by its id, or None."""
    return KNOWN.get(entry.get("id"))
