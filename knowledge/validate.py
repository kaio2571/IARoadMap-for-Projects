#!/usr/bin/env python3
"""Validate Knowledge Repository schemas, references, paths, and content hashes."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker, SchemaError
from referencing import Registry, Resource


SCHEMA_DIR = Path("knowledge/schemas")


def _load_json(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: cannot read valid UTF-8 JSON: {exc}") from exc


def _validate_schema(
    instance: Any,
    schema: dict[str, Any],
    label: str,
    registry: Registry,
) -> list[str]:
    validator = Draft202012Validator(
        schema, registry=registry, format_checker=FormatChecker()
    )
    errors = sorted(validator.iter_errors(instance), key=lambda item: list(map(str, item.path)))
    return [
        f"{label} at /{'/'.join(map(str, error.absolute_path))}: {error.message}"
        for error in errors
    ]


def validate_repository(root: Path) -> list[str]:
    """Return all validation errors; an empty list means the repository is valid."""
    root = root.resolve()
    errors: list[str] = []

    schema_paths = {
        "catalog": root / SCHEMA_DIR / "catalog.schema.json",
        "entry": root / SCHEMA_DIR / "entry.schema.json",
        "source": root / SCHEMA_DIR / "source.schema.json",
    }
    schemas: dict[str, dict[str, Any]] = {}
    for name, path in schema_paths.items():
        try:
            schema = _load_json(path)
            Draft202012Validator.check_schema(schema)
            schemas[name] = schema
        except (ValueError, SchemaError) as exc:
            errors.append(f"schema {name}: {exc}")

    if len(schemas) != 3:
        return errors

    # Resolve local relative $refs from the checked-in schema set. Never fetch
    # a schema from the network during validation.
    registry = Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema))
        for schema in schemas.values()
    )

    try:
        catalog = _load_json(root / "knowledge/catalog.json")
        source_registry = _load_json(root / "knowledge/sources/registry.json")
    except ValueError as exc:
        errors.append(str(exc))
        return errors

    errors.extend(_validate_schema(catalog, schemas["catalog"], "catalog", registry))
    errors.extend(_validate_schema(source_registry, schemas["source"], "source registry", registry))

    entries = catalog.get("entries", []) if isinstance(catalog, dict) else []
    sources = source_registry.get("sources", []) if isinstance(source_registry, dict) else []

    entry_ids = [item.get("id") for item in entries if isinstance(item, dict)]
    source_ids = [item.get("id") for item in sources if isinstance(item, dict)]
    if len(entry_ids) != len(set(entry_ids)):
        errors.append("catalog: duplicate entry IDs")
    if len(source_ids) != len(set(source_ids)):
        errors.append("source registry: duplicate source IDs")

    known_sources = set(source_ids)
    seen_paths: set[str] = set()
    for index, entry in enumerate(entries):
        label = f"entry[{index}]"
        errors.extend(_validate_schema(entry, schemas["entry"], label, registry))
        if not isinstance(entry, dict):
            continue

        for source_id in entry.get("sources", []):
            if source_id not in known_sources:
                errors.append(f"{label}: unknown source ID {source_id!r}")

        content_path = entry.get("content_path")
        expected_hash = entry.get("content_sha256")
        if not isinstance(content_path, str):
            continue
        if content_path in seen_paths:
            errors.append(f"{label}: duplicate content_path {content_path!r}")
        seen_paths.add(content_path)

        relative = Path(content_path)
        if relative.is_absolute() or ".." in relative.parts or "\\" in content_path or "\x00" in content_path:
            errors.append(f"{label}: unsafe content path {content_path!r}")
            continue

        target = (root / relative).resolve()
        try:
            target.relative_to(root)
        except ValueError:
            errors.append(f"{label}: content path escapes repository root")
            continue
        if not target.is_file():
            errors.append(f"{label}: content file does not exist: {content_path}")
            continue

        actual_hash = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual_hash != expected_hash:
            errors.append(f"{label}: SHA-256 mismatch for {content_path}")

    return errors


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    errors = validate_repository(root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    catalog = _load_json(root / "knowledge/catalog.json")
    registry = _load_json(root / "knowledge/sources/registry.json")
    print(
        "Knowledge Repository valid: "
        f"{len(catalog['entries'])} entries, {len(registry['sources'])} sources."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
