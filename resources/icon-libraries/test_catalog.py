#!/usr/bin/env python3
"""Validate pinned icon resources, local asset manifests and the query CLI."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath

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


def validate_imported_provider_icons() -> None:
    manifest_path = CATALOG / "provider-icons" / "manifest-1001.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assets = manifest.get("assets", [])
    if manifest.get("svg_count") != 1001 or len(assets) != 1001:
        fail("Imported Provider Icons manifest must contain exactly 1,001 SVGs")
    names = [item.get("name") for item in assets]
    paths = [item.get("path") for item in assets]
    if len(set(names)) != 1001 or len(set(paths)) != 1001:
        fail("Imported Provider Icons manifest contains duplicate names or paths")

    icon_dir = CATALOG / "provider-icons" / "icons"
    on_disk = sorted(icon_dir.glob("*.svg"))
    if len(on_disk) != 1001:
        fail(f"Expected 1,001 imported provider SVGs on disk; found {len(on_disk)}")

    for item in assets:
        rel = PurePosixPath(item["path"])
        if rel.is_absolute() or ".." in rel.parts:
            fail(f"Unsafe imported icon path: {item['path']}")
        path = CATALOG / rel
        if not path.is_file():
            fail(f"Missing imported provider SVG: {item['path']}")
        data = path.read_bytes()
        if len(data) != item["size_bytes"]:
            fail(f"Imported provider SVG size mismatch: {item['name']}")
        if git_blob_sha(data) != item["git_blob_sha"]:
            fail(f"Imported provider SVG Git blob SHA mismatch: {item['name']}")
        try:
            root = ET.fromstring(data)
        except ET.ParseError as exc:
            fail(f"Imported provider SVG XML invalid: {item['name']}: {exc}")
        if not str(root.tag).lower().endswith("svg"):
            fail(f"Imported file root element is not SVG: {item['name']}")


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
    imported = subprocess.run(
        [sys.executable, str(CATALOG / "catalog_cli.py"),
         "search", "adobe", "--collection", "provider-icons", "--json"],
        check=True, capture_output=True, text=True,
    )
    adobe = json.loads(imported.stdout)
    if len(adobe) < 1:
        fail("Catalog CLI cannot query the imported 1,001-icon collection")


def validate_agent_explorer() -> None:
    index_path = CATALOG / "index.html"
    instructions_path = CATALOG / "AGENTS.md"
    lucide_path = CATALOG / "lucide-index.json"
    if not index_path.is_file() or not instructions_path.is_file():
        fail("Agent-facing Icon Explorer or AGENTS.md is missing")
    html = index_path.read_text(encoding="utf-8")
    instructions = instructions_path.read_text(encoding="utf-8")
    for required in ("catalog.json", "manifest-1001.json", "lucide-index.json", "Baixar", "AGENTES E IAs"):
        if required not in html:
            fail(f"Icon Explorer is missing required feature/reference: {required}")
    if "explicitamente autorizados" not in instructions or "download --all" not in instructions:
        fail("Agent instructions do not clearly authorize and explain reuse/download")

    lucide = json.loads(lucide_path.read_text(encoding="utf-8"))
    if lucide.get("svg_count") != 2169 or len(lucide.get("assets", [])) != 2169:
        fail("Lucide index must contain all 2,169 SVG assets")
    if lucide.get("pinned_commit") != "a05d1700c9aad259b076faa696107d303823bec5":
        fail("Lucide index does not use the pinned upstream commit")
    names = [x.get("name") for x in lucide["assets"]]
    if len(names) != len(set(names)):
        fail("Lucide index contains duplicate SVG names")

    catalog = json.loads((CATALOG / "catalog.json").read_text(encoding="utf-8"))
    usage = catalog.get("agent_usage", {})
    if usage.get("searchable_assets", {}).get("total") != 3199:
        fail("Machine catalog does not advertise the expected 3,199 searchable assets")

    provider_cli = subprocess.run(
        [sys.executable, str(CATALOG / "catalog_cli.py"), "list", "--collection", "provider-icons", "--limit", "1200", "--json"],
        check=True, capture_output=True, text=True,
    )
    if len(json.loads(provider_cli.stdout)) != 1019:
        fail("Agent CLI should index 1,019 provider assets")
    lucide_cli = subprocess.run(
        [sys.executable, str(CATALOG / "catalog_cli.py"), "list", "--collection", "lucide", "--limit", "2200", "--json"],
        check=True, capture_output=True, text=True,
    )
    if len(json.loads(lucide_cli.stdout)) != 2169:
        fail("Agent CLI does not expose all Lucide assets")
    help_result = subprocess.run(
        [sys.executable, str(CATALOG / "catalog_cli.py"), "download", "--help"],
        check=True, capture_output=True, text=True,
    )
    if "--all" not in help_result.stdout or "--asset-id" not in help_result.stdout:
        fail("Agent download CLI is missing batch or individual download options")


def main() -> None:
    validate_lucide()
    validate_openai_assets()
    validate_provider_assets()
    validate_imported_provider_icons()
    validate_machine_catalog()
    validate_agent_explorer()
    print("Icon catalog validation passed: 3,199 searchable assets, Icon Explorer, agent instructions and verified downloads.")


if __name__ == "__main__":
    main()
