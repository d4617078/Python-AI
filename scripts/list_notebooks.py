#!/usr/bin/env python3
"""Generate a markdown table of contents for all notebooks in the repo."""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path
from typing import Iterable


def _natural_key(text: str) -> list[object]:
    """Turn a string into a key that sorts numbers numerically."""
    import re

    pieces: list[str] = re.split(r"(\d+)", text)
    key: list[object] = []
    for piece in pieces:
        if piece.isdigit():
            key.append(int(piece))
        elif piece:
            key.append(piece.lower())
    return key


def _path_key(path: Path) -> list[object]:
    return [_natural_key(part) for part in path.parts]


def generate_markdown(root: Path) -> str:
    groups: dict[str, list[Path]] = defaultdict(list)

    for notebook in sorted(root.rglob("*.ipynb"), key=_path_key):
        relative = notebook.relative_to(root)
        if relative.parts[0].startswith("."):
            # Skip hidden directories such as .venv
            continue
        groups[relative.parts[0]].append(relative)

    lines: list[str] = ["# Notebook Table of Contents", ""]

    for top_level in sorted(groups, key=_natural_key):
        lines.append(f"## {top_level}")
        subgroups: dict[str, list[Path]] = defaultdict(list)
        for rel_path in groups[top_level]:
            if len(rel_path.parts) > 2:
                subgroups[rel_path.parts[1]].append(rel_path)
            else:
                subgroups[""].append(rel_path)

        for subgroup in sorted(subgroups, key=_natural_key):
            notebooks = sorted(subgroups[subgroup], key=_path_key)
            if subgroup:
                lines.append(f"- {subgroup}")
                for rel_path in notebooks:
                    lines.append(
                        f"  - [{rel_path.name}]({rel_path.as_posix()})"
                    )
            else:
                for rel_path in notebooks:
                    lines.append(
                        f"- [{rel_path.name}]({rel_path.as_posix()})"
                    )
        lines.append("")

    return "\n".join(lines).strip() + "\n"


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root",
        nargs="?",
        default=Path.cwd(),
        type=Path,
        help="Repository root (defaults to current working directory)",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)

    root_path = args.root.resolve()
    if not root_path.exists():
        parser.error(f"root path {root_path} does not exist")

    markdown = generate_markdown(root_path)
    sys.stdout.write(markdown)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
