#!/usr/bin/env python3
"""Safely import the cataloged 1,001-SVG provider icon archive."""

from __future__ import annotations

import argparse
import hashlib
import json
import stat
import tarfile
import zipfile
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET

EXPECTED_SHA256 = "d5de20a547b91c705ec90a4b5102c55861f6551e516efaa27618543d30fbbb9f"
EXPECTED_COUNT = 1001
ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "resources" / "icon-libraries"
DESTINATION = CATALOG / "provider-icons" / "icons"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def safe_basename(name: str) -> str:
    normalized = name.replace("\\", "/")
    path = PurePosixPath(normalized)
    if path.is_absolute() or ".." in path.parts:
        raise SystemExit(f"Unsafe archive path: {name}")
    if not path.name.lower().endswith(".svg"):
        raise SystemExit(f"Unexpected non-SVG asset: {name}")
    return path.name


def read_archive(archive: Path) -> dict[str, bytes]:
    result: dict[str, bytes] = {}
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as bundle:
            for info in bundle.infolist():
                if info.is_dir():
                    continue
                mode = (info.external_attr >> 16) & 0xFFFF
                if stat.S_ISLNK(mode):
                    raise SystemExit(f"Symlink not allowed: {info.filename}")
                name = safe_basename(info.filename)
                if name in result:
                    raise SystemExit(f"Duplicate SVG basename: {name}")
                result[name] = bundle.read(info)
    elif tarfile.is_tarfile(archive):
        with tarfile.open(archive, "r:*") as bundle:
            for member in bundle.getmembers():
                if member.isdir():
                    continue
                if not member.isfile():
                    raise SystemExit(f"Non-regular archive entry: {member.name}")
                name = safe_basename(member.name)
                if name in result:
                    raise SystemExit(f"Duplicate SVG basename: {name}")
                stream = bundle.extractfile(member)
                if stream is None:
                    raise SystemExit(f"Cannot read archive entry: {member.name}")
                result[name] = stream.read()
    else:
        raise SystemExit("Unsupported archive. Supply a ZIP or TAR.GZ file.")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument(
        "--allow-new-archive",
        action="store_true",
        help="Permit a different SHA-256 after manual provenance review.",
    )
    args = parser.parse_args()
    archive = args.archive.expanduser().resolve()
    if not archive.is_file():
        raise SystemExit(f"Archive not found: {archive}")

    archive_hash = sha256(archive.read_bytes())
    if archive_hash != EXPECTED_SHA256 and not args.allow_new_archive:
        raise SystemExit(
            "Archive SHA-256 does not match the previously cataloged package. "
            "Review provenance, then use --allow-new-archive explicitly."
        )

    assets = read_archive(archive)
    if len(assets) != EXPECTED_COUNT:
        raise SystemExit(f"Expected {EXPECTED_COUNT} unique SVGs; found {len(assets)}.")

    records = []
    for name, data in sorted(assets.items()):
        if not data or b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
            raise SystemExit(f"Empty SVG or DTD/ENTITY declaration: {name}")
        try:
            root = ET.fromstring(data)
        except ET.ParseError as exc:
            raise SystemExit(f"Invalid SVG XML {name}: {exc}")
        if not str(root.tag).lower().endswith("svg"):
            raise SystemExit(f"XML root is not SVG: {name}")
        records.append({
            "asset_id": "provider-icons:bulk-" + Path(name).stem,
            "name": name,
            "brand": None,
            "format": "svg",
            "path": "provider-icons/icons/" + name,
            "size_bytes": len(data),
            "sha256": sha256(data),
            "git_blob_sha": git_blob_sha(data),
        })

    DESTINATION.mkdir(parents=True, exist_ok=True)
    for record in records:
        destination = CATALOG / record["path"]
        if destination.exists():
            raise SystemExit(f"Refusing to overwrite existing asset: {destination}")
        destination.write_bytes(assets[record["name"]])

    manifest = {
        "schema_version": "1.0",
        "resource_id": "provider-icons-1001",
        "archive_filename": archive.name,
        "archive_sha256": archive_hash,
        "svg_count": len(records),
        "assets": records,
    }
    manifest_path = CATALOG / "provider-icons" / "manifest-1001.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Imported and validated {len(records)} SVGs.")
    print(f"Archive SHA-256: {archive_hash}")
    print(f"Manifest: {manifest_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
