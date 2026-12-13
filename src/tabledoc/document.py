"""tabledoc export --json: the description as one JSON document, for other programs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .description import Description
from .report import SpecError

#: The path that writes to standard output.
STDOUT = "-"


def render(d: Description) -> bytes:
    """:meth:`Description.to_dict` as UTF-8 JSON, keys in their fixed order, with a final newline."""
    return (json.dumps(d.to_dict(), ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def export(d: Description, out: Path, *, force: bool = False) -> list[str]:
    """Write :func:`render` to the file ``out``, or to standard output when ``out`` is ``-``.
    Refused when the file is already there, unless ``force``."""
    rendered = render(d)
    if str(out) == STDOUT:
        sys.stdout.buffer.write(rendered)
        sys.stdout.flush()
        return []
    if ".fdl" in out.resolve().parts:
        raise SpecError(f"{out} is inside .fdl/, which only fdl writes; give a path outside it")
    if out.is_dir():
        raise SpecError(f"{out} is a folder; give a file")
    if out.exists() and not force:
        raise SpecError(f"{out} is already there; give --force to replace it")
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(rendered)
    except OSError as exc:
        raise SpecError(f"cannot write {out}: {exc}") from exc
    return [out.name]
