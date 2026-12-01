#!/usr/bin/env python3
"""Validate pinned icon resources, local asset manifests and the query CLI."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "resources" / "icon-libraries"


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def validate_lucide() -> None:
    manifest_path = CATALOG / "lucide-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["version"] != "1.85.0":
        fail("Lucide version drifted from 1.85.0")
    submodule = CATALOG / "lucide"
    icons = submodule / "icons"
    if not icons.is_dir():
        fail("Lucide submodule is missing; checkout with submodules enabled")
    result = subprocess.run(
        ["git", "-C", str(submodule), "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True,
    )
    if result.stdout.strip() != manifest["pinned_commit"]:
        fail(f"Lucide submodule commit mismatch: {result.stdout.strip()}")
    expected = manifest["contents"]
    svg_files = sorted(icons.glob("*.svg"))
    json_files = sorted(icons.glob("*.json"))
    if len(svg_files) != expected["svg_icons"]:
        fail(f"Lucide SVG count mismatch: {len(svg_files)}")
    if len(json_files) != expected["json_metadata_files"]:
        fail(f"Lucide JSON metadata count mismatch: {len(json_files)}")
    for path in svg_files:
        try:
            ET.parse(path)
        except ET.ParseError as exc:
            fail(f"Invalid Lucide SVG {path.name}: {exc}")


def validate_openai_assets() -> None:
    root = CATALOG / "openai-chatgpt"
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assets = manifest["asset_integrity"]
    if len(assets) != 11 or manifest["contents"]["total_svg_assets"] != 11:
        fail("OpenAI asset inventory must contain exactly 11 SVGs")
    for item in assets:
        path = root / item["path"]
        if not path.is_file():
            fail(f"Missing OpenAI SVG: {item['path']}")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            fail(f"SHA-256 mismatch for {item['path']}")
        if len(data) != item["size_bytes"]:
            fail(f"Size mismatch for {item['path']}")
        try:
            ET.fromstring(data)
        except ET.ParseError as exc:
            fail(f"Invalid OpenAI SVG {item['path']}: {exc}")
    license_text = (root / "DEVKIT-LICENSE.txt").read_text(encoding="utf-8")
    if "NONCOMMERCIAL LICENSE" not in license_text.upper():
        fail("DevKit license notice is missing")
    if "trademarks, logos, or branded visual assets" not in license_text:
        fail("DevKit license scope exclusion is missing")


def validate_provider_assets() -> None:
    manifest_path = CATALOG / "provider-icons" / "ialocal-curated" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["asset_count"] != 18 or len(manifest["assets"]) != 18:
        fail("IAlocal curated provider asset count must be exactly 18")
    for item in manifest["assets"]:
        path = manifest_path.parent / item["path"]
        if not path.is_file():
            fail(f"Missing provider asset: {item['path']}")
        data = path.read_bytes()
        if len(data) != item["size_bytes"]:
            fail(f"Size mismatch for provider asset: {item['file']}")
        if git_blob_sha(data) != item["git_blob_sha"]:
            fail(f"Git blob SHA mismatch for provider asset: {item['file']}")
        if path.suffix.lower() == ".svg":
            try:
                ET.fromstring(data)
            except ET.ParseError as exc:
                fail(f"Invalid provider SVG {item['file']}: {exc}")
    for doc in manifest["docs"]:
        if not (manifest_path.parent / doc).is_file():
            fail(f"Missing provider attribution document: {doc}")


def validate_machine_catalog() -> None:
    catalog = json.loads((CATALOG / "catalog.json").read_text(encoding="utf-8"))
    assets = catalog.get("assets", [])
    ids = [a["asset_id"] for a in assets]
    if len(ids) != len(set(ids)):
        fail("Catalog contains duplicate asset IDs")
    paths = [a["path"] for a in assets]
    if len(paths) != len(set(paths)):
        fail("Catalog contains duplicate asset paths")
    for item in assets:
        path = ROOT / item["path"]
        if not path.is_file():
            fail(f"Catalog points to missing local file: {item['path']}")
        data = path.read_bytes()
        if item.get("git_blob_sha") and git_blob_sha(data) != item["git_blob_sha"]:
            fail(f"Catalog Git blob SHA mismatch: {item['path']}")
        if item.get("sha256") and hashlib.sha256(data).hexdigest() != item["sha256"]:
            fail(f"Catalog SHA-256 mismatch: {item['path']}")
    result = subprocess.run(
        [sys.executable, str(CATALOG / "catalog_cli.py"),
         "search", "qwen", "--collection", "provider-icons", "--json"],
        check=True, capture_output=True, text=True,
    )
    found = json.loads(result.stdout)
    if len(found) < 3:
        fail("Catalog CLI did not find the expected Qwen/Qwen TTS provider assets")


def main() -> None:
    validate_lucide()
    validate_openai_assets()
    validate_provider_assets()
    validate_machine_catalog()
    print("Icon catalog validation passed: 2,169 Lucide icons + 29 local assets.")


if __name__ == "__main__":
    main()
