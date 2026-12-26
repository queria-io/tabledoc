"""Where a description came from: the Git working copy around the root."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any


def _git(root: Path, *args: str) -> str | None:
    try:
        done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)
    except FileNotFoundError:
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def ignored(root: Path, paths: list[str]) -> set[str]:
    """Those of ``paths`` (under ``root``) that Git ignores and does not track; none outside Git."""
    if not paths:
        return set()
    # Git answers nothing at all when one of the paths goes through a linked folder.
    real = {p: str((root / p).parent.resolve() / (root / p).name) for p in paths}
    try:
        done = subprocess.run(
            ["git", "-C", str(root), "check-ignore", "-z", "--stdin"],
            input="\0".join(real.values()) + "\0",
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return set()
    found = set(done.stdout.split("\0")) if done.returncode == 0 else set()
    return {p for p in paths if real[p] in found}


def https(url: str) -> str:
    """A remote URL as https, without credentials or `.git`: git@github.com:a/b.git -> https://github.com/a/b."""
    scp = re.fullmatch(r"(?:[^@/]+@)?([^:/]+):(?!//)(.+)", url)
    if scp:
        url = f"https://{scp.group(1)}/{scp.group(2)}"
    url = re.sub(r"^(?:ssh|git|http)://", "https://", url)
    url = re.sub(r"^https://[^@/]+@", "https://", url)
    return url.removesuffix("/").removesuffix(".git")


def source(root: Path) -> dict[str, Any] | None:
    """{repository, commit, path, dirty}, or None outside Git."""
    top = _git(root, "rev-parse", "--show-toplevel")
    commit = _git(root, "rev-parse", "HEAD")
    if top is None or commit is None:
        return None
    remote = _git(root, "remote", "get-url", "origin")
    repository = https(remote) if remote else ""
    status = _git(root, "status", "--porcelain")
    path = root.resolve().relative_to(Path(top).resolve()).as_posix()
    return {
        **({"repository": repository} if repository.startswith("https://") else {}),
        "commit": commit,
        "path": "" if path == "." else path,
        "dirty": bool(status),
    }
