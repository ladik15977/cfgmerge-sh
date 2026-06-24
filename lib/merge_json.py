#!/usr/bin/env python3
"""Merge layered JSON configuration files."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def deep_merge(base: dict[str, Any], overlay: dict[str, Any]) -> dict[str, Any]:
    """Merge overlay into base and return base."""
    for key, value in overlay.items():
        if value is None:
            base.pop(key, None)
        elif isinstance(value, dict) and isinstance(base.get(key), dict):
            deep_merge(base[key], value)
        else:
            base[key] = value
    return base


def load_object(path: Path) -> dict[str, Any]:
    """Load one JSON object from path."""
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"{path}: {exc.strerror}") from exc
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON at line {exc.lineno}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path}: top-level value must be an object")
    return data


def merge_paths(paths: list[Path]) -> dict[str, Any]:
    """Merge paths from left to right."""
    if not paths:
        raise ValueError("at least one config file is required")
    merged: dict[str, Any] = {}
    for path in paths:
        deep_merge(merged, load_object(path))
    return merged


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="cfgmerge",
        description="Merge layered JSON config files from left to right.",
    )
    parser.add_argument("files", nargs="+", type=Path, metavar="FILE")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        merged = merge_paths(args.files)
    except ValueError as exc:
        print(f"cfgmerge: {exc}", file=sys.stderr)
        return 2
    json.dump(merged, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
