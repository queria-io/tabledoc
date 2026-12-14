"""The identifiers tabledoc knows by name: the code systems in `entities.json`.

`entities.json` is written by `scripts/entities.py` from the entities of queria-io/vocabulary,
where new names are added first.

A column's `entity` names its code system. A name tabledoc knows means the same code
system in every dataset, so columns that name it join. Each code system lists the forms
its values come in, by number of digits, and which shorter form a longer one starts with.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

#: name -> {title, url, forms: [{digits, starts_with?, title}]}.
KNOWN: dict[str, dict[str, Any]] = json.loads((Path(__file__).parent / "entities.json").read_text(encoding="utf-8"))
