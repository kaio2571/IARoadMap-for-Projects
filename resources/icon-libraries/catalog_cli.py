#!/usr/bin/env python3
"""Query the IARoadMap icon catalog and resolve individual assets."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CATALOG_DIR = Path(__file__).resolve().parent
ROOT = CATALOG_DIR.parents[1]
CATALOG_FILE = CATALOG_DIR / "catalog.json"
RAW_ROOT = "https://raw.githubusercontent.com/kaio2571/IARoadMap-for-Projects/main/"


def load_catalog() -> dict:
    return json.loads(CATALOG_FILE.read_text(encoding="utf-8"))


def enrich(record: dict, collections: dict) -> dict:
    item = dict(record)
    collection = collections.get(item["collection_id"], {})
    rel = item.get("path")
    local_file = ROOT / rel if rel else None
    item["local"] = bool(local_file and local_file.is_file())
    item["local_path"] = str(local_file) if item["local"] else None
    if item["collection_id"] == "lucide":
        item["raw_url"] = collection["raw_base_url"] + item["name"] + ".svg"
    elif rel:
        item["raw_url"] = RAW_ROOT + rel
    return item


def collect_records(catalog: dict) -> tuple[list[dict], dict]:
    collections = {c["id"]: c for c in catalog.get("collections", [])}
    records = [enrich(a, collections) for a in catalog.get("assets", [])]
    known_ids = {item["asset_id"] for item in records}

    imported_manifest = CATALOG_DIR / "provider-icons" / "manifest-1001.json"
    if imported_manifest.is_file():
        manifest = json.loads(imported_manifest.read_text(encoding="utf-8"))
        for asset in manifest.get("assets", []):
            name = asset.get("name")
            rel = asset.get("path")
            if not name or not rel:
                continue
            asset_id = asset.get("asset_id") or "provider-icons:bulk-" + Path(name).stem
            if asset_id in known_ids:
                continue
            records.append(enrich({
                "asset_id": asset_id,
                "collection_id": "provider-icons",
                "name": name,
                "brand": asset.get("brand"),
                "format": asset.get("format", "svg"),
                "path": "resources/icon-libraries/" + rel,
                "size_bytes": asset.get("size_bytes"),
                "git_blob_sha": asset.get("git_blob_sha"),
                "source_archive_sha256": manifest.get("archive_sha256"),
            }, collections))
            known_ids.add(asset_id)

    lucide_icons = CATALOG_DIR / "lucide" / "icons"
    if lucide_icons.is_dir():
        for path in sorted(lucide_icons.glob("*.svg")):
            asset_id = "lucide:" + path.stem
            if asset_id in known_ids:
                continue
            records.append(enrich({
                "asset_id": asset_id,
                "collection_id": "lucide",
                "name": path.stem,
                "brand": "Lucide",
                "format": "svg",
                "path": str(path.relative_to(ROOT)),
            }, collections))
            known_ids.add(asset_id)
    return records, collections


def emit(items: list[dict], as_json: bool) -> None:
    if as_json:
        print(json.dumps(items, ensure_ascii=False, indent=2))
        return
    for item in items:
        status = "local" if item.get("local") else "not-local"
        print(
            f'{item["asset_id"]}\t{item.get("brand") or ""}\t'
            f'{item.get("format", "")}\t{status}\t'
            f'{item.get("path", "")}\t{item.get("raw_url", "")}'
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)

    search = sub.add_parser("search", help="Search by name, brand or asset ID")
    search.add_argument("query")
    search.add_argument("--collection")
    search.add_argument("--limit", type=int, default=100)
    search.add_argument("--json", action="store_true")

    listing = sub.add_parser("list", help="List catalog assets")
    listing.add_argument("--collection")
    listing.add_argument("--limit", type=int, default=5000)
    listing.add_argument("--json", action="store_true")

    get = sub.add_parser("get", help="Resolve one exact asset ID")
    get.add_argument("asset_id")
    get.add_argument("--json", action="store_true")

    args = parser.parse_args()
    catalog = load_catalog()
    records, collections = collect_records(catalog)

    if args.action == "search":
        query = args.query.casefold().strip()
        if not query:
            parser.error("query cannot be empty")
        matches = [
            item for item in records
            if (not args.collection or item["collection_id"] == args.collection)
            and query in " ".join([
                item.get("asset_id", ""),
                item.get("name", ""),
                item.get("brand") or "",
                " ".join(item.get("tags", [])),
            ]).casefold()
        ][:max(1, args.limit)]
    elif args.action == "list":
        if args.collection and args.collection not in collections:
            print(f"Unknown collection: {args.collection}", file=sys.stderr)
            return 2
        matches = [
            item for item in records
            if not args.collection or item["collection_id"] == args.collection
        ][:max(1, args.limit)]
        if args.collection == "lucide" and not (CATALOG_DIR / "lucide" / "icons").is_dir():
            print(
                "Lucide submodule is not initialized. Run: "
                + collections["lucide"]["checkout_command"],
                file=sys.stderr,
            )
    else:
        matches = [item for item in records if item["asset_id"] == args.asset_id]
        if not matches and args.asset_id.startswith("lucide:"):
            name = args.asset_id.split(":", 1)[1]
            if name and "/" not in name and "\\" not in name:
                matches = [enrich({
                    "asset_id": args.asset_id,
                    "collection_id": "lucide",
                    "name": name,
                    "brand": "Lucide",
                    "format": "svg",
                    "path": f"resources/icon-libraries/lucide/icons/{name}.svg",
                }, collections)]
        if not matches:
            print(f"Asset not found: {args.asset_id}", file=sys.stderr)
            return 1

    emit(matches, args.json)
    return 0 if matches else 1


if __name__ == "__main__":
    raise SystemExit(main())
