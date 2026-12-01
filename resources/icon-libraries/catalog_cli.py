#!/usr/bin/env python3
"""Search, resolve and download IARoadMap icon assets for agents."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path, PurePosixPath

CATALOG_DIR = Path(__file__).resolve().parent
ROOT = CATALOG_DIR.parents[1]
CATALOG_FILE = CATALOG_DIR / "catalog.json"
RAW_ROOT = "https://raw.githubusercontent.com/kaio2571/IARoadMap-for-Projects/main/"
USER_AGENT = "IARoadMap-IconCatalog/1.0"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def enrich(record: dict, collections: dict) -> dict:
    item = dict(record)
    collection = collections.get(item["collection_id"], {})
    rel = item.get("path")
    local_file = ROOT / rel if rel else None
    item["local"] = bool(local_file and local_file.is_file())
    item["local_path"] = str(local_file) if item["local"] else None
    if item["collection_id"] == "lucide":
        item["raw_url"] = collection["raw_base_url"] + PurePosixPath(rel).name
    elif rel:
        item["raw_url"] = RAW_ROOT + rel
    item.setdefault("format", PurePosixPath(rel or item.get("name", "")).suffix.lstrip(".").lower())
    item.setdefault("name", PurePosixPath(rel or "").name)
    return item


def collect_records(catalog: dict) -> tuple[list[dict], dict]:
    collections = {c["id"]: c for c in catalog.get("collections", [])}
    records = [enrich(a, collections) for a in catalog.get("assets", [])]
    known_ids = {item["asset_id"] for item in records}

    provider_manifest = CATALOG_DIR / "provider-icons" / "manifest-1001.json"
    if provider_manifest.is_file():
        manifest = load_json(provider_manifest)
        for asset in manifest.get("assets", []):
            name = asset.get("name")
            rel = asset.get("path")
            asset_id = asset.get("asset_id")
            if not name or not rel or not asset_id or asset_id in known_ids:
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

    lucide_index = CATALOG_DIR / "lucide-index.json"
    if lucide_index.is_file():
        manifest = load_json(lucide_index)
        for asset in manifest.get("assets", []):
            asset_id = asset.get("asset_id")
            if not asset_id or asset_id in known_ids:
                continue
            records.append(enrich({
                "asset_id": asset_id,
                "collection_id": "lucide",
                "name": asset["name"],
                "brand": "Lucide",
                "format": "svg",
                "path": asset["path"],
                "size_bytes": asset.get("size_bytes"),
                "git_blob_sha": asset.get("git_blob_sha"),
                "upstream_commit": manifest["pinned_commit"],
            }, collections))
            known_ids.add(asset_id)
    return records, collections


def search_records(records: list[dict], query: str | None, collection: str | None) -> list[dict]:
    normalized = (query or "").casefold().strip()
    matches = []
    for item in records:
        if collection and item["collection_id"] != collection:
            continue
        if normalized:
            haystack = " ".join([
                item.get("asset_id", ""),
                item.get("name", ""),
                item.get("brand") or "",
                item.get("path", ""),
                " ".join(item.get("tags", [])),
            ]).casefold()
            if normalized not in haystack:
                continue
        matches.append(item)
    return matches


def emit(items: list[dict], as_json: bool) -> None:
    if as_json:
        print(json.dumps(items, ensure_ascii=False, indent=2))
        return
    for item in items:
        status = "local" if item.get("local") else "upstream"
        print(
            f'{item["asset_id"]}\t{item.get("brand") or ""}\t'
            f'{item.get("format", "")}\t{status}\t'
            f'{item.get("path", "")}\t{item.get("raw_url", "")}'
        )


def fetch_asset(item: dict, output_dir: Path, force: bool = False, retries: int = 3) -> tuple[str, bool, str]:
    rel = PurePosixPath(item.get("path", ""))
    if rel.is_absolute() or ".." in rel.parts or rel.parts[:2] != ("resources", "icon-libraries"):
        return item["asset_id"], False, "unsafe repository path"
    relative = PurePosixPath(*rel.parts[2:])
    target = output_dir / Path(*relative.parts)
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists() and not force:
        existing = target.read_bytes()
        git_ok = not item.get("git_blob_sha") or git_blob_sha(existing) == item["git_blob_sha"]
        sha_ok = not item.get("sha256") or hashlib.sha256(existing).hexdigest() == item["sha256"]
        if git_ok and sha_ok:
            return item["asset_id"], True, "already present"
        return item["asset_id"], False, "file exists with different content; use --force"

    request = urllib.request.Request(item["raw_url"], headers={"User-Agent": USER_AGENT})
    payload = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                payload = response.read()
            break
        except urllib.error.HTTPError as exc:
            if exc.code not in (408, 425, 429, 500, 502, 503, 504) or attempt + 1 == retries:
                return item["asset_id"], False, f"HTTP {exc.code}"
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt + 1 == retries:
                return item["asset_id"], False, str(exc)
        time.sleep(1.5 * (attempt + 1))
    if payload is None:
        return item["asset_id"], False, "download returned no data"

    if item.get("git_blob_sha") and git_blob_sha(payload) != item["git_blob_sha"]:
        return item["asset_id"], False, "Git blob SHA mismatch"
    if item.get("sha256") and hashlib.sha256(payload).hexdigest() != item["sha256"]:
        return item["asset_id"], False, "SHA-256 mismatch"

    temporary = target.with_name(target.name + ".part")
    temporary.write_bytes(payload)
    temporary.replace(target)
    return item["asset_id"], True, str(target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)

    search = sub.add_parser("search", help="Search by filename, brand, ID or path")
    search.add_argument("query")
    search.add_argument("--collection", choices=["provider-icons", "lucide", "openai-chatgpt"])
    search.add_argument("--limit", type=int, default=100)
    search.add_argument("--json", action="store_true")

    listing = sub.add_parser("list", help="List indexed assets")
    listing.add_argument("--collection", choices=["provider-icons", "lucide", "openai-chatgpt"])
    listing.add_argument("--limit", type=int, default=5000)
    listing.add_argument("--json", action="store_true")

    get = sub.add_parser("get", help="Resolve one exact asset ID")
    get.add_argument("asset_id")
    get.add_argument("--json", action="store_true")

    download = sub.add_parser("download", help="Download one asset, search results or an entire collection")
    selector = download.add_mutually_exclusive_group(required=True)
    selector.add_argument("--asset-id", action="append", help="Exact asset ID; can be repeated")
    selector.add_argument("--query", help="Download every search result for this query")
    selector.add_argument("--all", action="store_true", help="Download all assets in the selected collection")
    download.add_argument("--collection", choices=["provider-icons", "lucide", "openai-chatgpt"])
    download.add_argument("--output", type=Path, default=Path("./icons"))
    download.add_argument("--workers", type=int, default=4)
    download.add_argument("--force", action="store_true", help="Replace existing files with different content")

    args = parser.parse_args()
    catalog = load_json(CATALOG_FILE)
    records, _ = collect_records(catalog)

    if args.action == "search":
        matches = search_records(records, args.query, args.collection)[:max(1, args.limit)]
        emit(matches, args.json)
        return 0 if matches else 1
    if args.action == "list":
        matches = search_records(records, None, args.collection)[:max(1, args.limit)]
        emit(matches, args.json)
        return 0 if matches else 1
    if args.action == "get":
        matches = [item for item in records if item["asset_id"] == args.asset_id]
        if not matches:
            print(f"Asset not found: {args.asset_id}", file=sys.stderr)
            return 1
        emit(matches, args.json)
        return 0

    if args.all and not args.collection:
        parser.error("--all requires --collection")
    if args.query:
        matches = search_records(records, args.query, args.collection)
    elif args.asset_id:
        wanted = set(args.asset_id)
        matches = [item for item in records if item["asset_id"] in wanted]
        missing = wanted - {item["asset_id"] for item in matches}
        if missing:
            print("Unknown asset IDs: " + ", ".join(sorted(missing)), file=sys.stderr)
            return 1
    else:
        matches = search_records(records, None, args.collection)
    if not matches:
        print("No matching assets.", file=sys.stderr)
        return 1

    output = args.output.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    workers = max(1, min(args.workers, 8))
    success, failures = 0, []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(fetch_asset, item, output, args.force): item for item in matches}
        for future in as_completed(futures):
            asset_id, ok, detail = future.result()
            if ok:
                success += 1
            else:
                failures.append((asset_id, detail))
    print(f"Downloaded or verified {success}/{len(matches)} asset(s) in {output}")
    if failures:
        for asset_id, reason in failures[:50]:
            print(f"FAILED\t{asset_id}\t{reason}", file=sys.stderr)
        if len(failures) > 50:
            print(f"... {len(failures) - 50} additional failures omitted", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
