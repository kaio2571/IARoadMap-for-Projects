#!/usr/bin/env python3
"""Validate pinned icon resources, SVG integrity, hashes and license boundaries."""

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
        check=True,
        capture_output=True,
        text=True,
    )
    actual_commit = result.stdout.strip()
    if actual_commit != manifest["pinned_commit"]:
        fail(f"Lucide submodule commit mismatch: {actual_commit}")

    svg_files = sorted(icons.glob("*.svg"))
    json_files = sorted(icons.glob("*.json"))
    expected = manifest["contents"]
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
        digest = hashlib.sha256(data).hexdigest()
        if digest != item["sha256"]:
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
        fail("DevKit license scope exclusion for branded assets is missing")
    readme = (root / "README.md").read_text(encoding="utf-8")
    if "não são cobertos" not in readme and "não concede direitos" not in readme:
        fail("OpenAI brand licensing warning is missing")


def main() -> None:
    validate_lucide()
    validate_openai_assets()
    print("Icon resource validation passed: Lucide 1.85.0 + 11 OpenAI SVG assets.")


if __name__ == "__main__":
    main()
