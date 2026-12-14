"""Write src/tabledoc/entities.json from the entities of queria-io/vocabulary.

    uv run python scripts/entities.py ../vocabulary           # write it
    uv run python scripts/entities.py ../vocabulary --check   # fail if it differs

The vocabulary keeps one file per country (entities/<country>.yml). Japan comes first,
then the other countries in the order of their codes, as the vocabulary says to read them.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

TARGET = Path(__file__).resolve().parent.parent / "src" / "tabledoc" / "entities.json"


def read(root: Path) -> list[dict]:
    files = sorted((root / "entities").glob("*.yml"), key=lambda p: (p.stem != "jp", p.stem))
    return [e for p in files for e in yaml.safe_load(p.read_text(encoding="utf-8"))]


def form(f: dict) -> dict:
    return {"digits": f["digits"], **({"starts_with": f["starts_with"]} if "starts_with" in f else {}), "title": f["title"]["en"]}


def known(entities: list[dict]) -> dict:
    return {e["name"]: {"title": e["title"]["en"], "url": e["url"], "forms": [form(f) for f in e["forms"]]} for e in entities}


def dump(entries: dict) -> str:
    def one(name: str, e: dict) -> str:
        forms = ",\n".join(f"      {{ {json.dumps(f, ensure_ascii=False)[1:-1]} }}" for f in e["forms"])
        return f'  {json.dumps(name)}: {{\n    "title": {json.dumps(e["title"], ensure_ascii=False)},\n    "url": {json.dumps(e["url"])},\n    "forms": [\n{forms}\n    ]\n  }}'
    return "{\n" + ",\n".join(one(n, e) for n, e in entries.items()) + "\n}\n"


if __name__ == "__main__":
    text = dump(known(read(Path(sys.argv[1]))))
    if "--check" in sys.argv[2:]:
        same = TARGET.read_text(encoding="utf-8") == text
        print("ok" if same else f"{TARGET.name} differs from the vocabulary: run scripts/entities.py without --check", file=sys.stderr)
        sys.exit(0 if same else 1)
    TARGET.write_text(text, encoding="utf-8")
