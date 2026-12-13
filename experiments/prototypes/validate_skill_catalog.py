"""Structural validator for the portable Agent Skills catalogue.

Validates repository metadata and package shape only; not model routing,
semantic quality, or runtime integration.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
EXPECTED_COUNT = 50
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

class SkillCatalogError(ValueError):
    pass

def _load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SkillCatalogError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise SkillCatalogError(f"expected JSON object in {path}")
    return value

def _frontmatter(path: Path) -> tuple[dict[str, str], str]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise SkillCatalogError(f"cannot read {path}: {exc}") from exc
    if not lines or lines[0] != "---":
        raise SkillCatalogError(f"{path}: frontmatter must start at first line")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise SkillCatalogError(f"{path}: closing frontmatter delimiter missing") from exc
    metadata: dict[str, str] = {}
    for line in lines[1:end]:
        if ": " not in line:
            raise SkillCatalogError(f"{path}: malformed frontmatter line {line!r}")
        key, value = line.split(": ", 1)
        if key in metadata:
            raise SkillCatalogError(f"{path}: duplicate key {key}")
        if key == "description":
            try:
                parsed = json.loads(value)
            except json.JSONDecodeError as exc:
                raise SkillCatalogError(f"{path}: description must be a quoted scalar") from exc
            if not isinstance(parsed, str):
                raise SkillCatalogError(f"{path}: description must be a string")
            metadata[key] = parsed
        else:
            metadata[key] = value
    return metadata, "\n".join(lines[end + 1:])

def validate_catalog(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    skills_dir = root / "skills"
    try:
        catalog = _load_json(skills_dir / "catalog.json")
        taxonomy = _load_json(root / "experiments" / "prototypes" / "domain_taxonomy.json")
    except SkillCatalogError as exc:
        return [str(exc)]
    entries = catalog.get("skills")
    if not isinstance(entries, list):
        return ["catalog.skills must be an array"]
    if catalog.get("count") != EXPECTED_COUNT or len(entries) != EXPECTED_COUNT:
        errors.append(f"expected exactly {EXPECTED_COUNT} skills; manifest={catalog.get('count')!r}, entries={len(entries)}")
    if catalog.get("format") != "Agent Skills":
        errors.append("catalog.format must be Agent Skills")
    if catalog.get("status") != "CONTENT_CATALOG_ONLY_RUNTIME_NOT_INTEGRATED":
        errors.append("catalog must disclose runtime integration is not implemented")
    domains = taxonomy.get("domains")
    if not isinstance(domains, list):
        errors.append("DISS taxonomy domains must be an array")
        known_domains: set[str] = set()
    else:
        known_domains = {item.get("domain_id", item.get("id")) for item in domains if isinstance(item, dict)}
    names: set[str] = set()
    paths: set[str] = set()
    expected_dirs: set[str] = set()
    for entry in entries:
        if not isinstance(entry, dict):
            errors.append("catalog entry is not an object")
            continue
        name, path_value, description = entry.get("name"), entry.get("path"), entry.get("description")
        domain_ids = entry.get("domain_ids")
        if not isinstance(name, str) or not NAME_RE.fullmatch(name) or len(name) > 64 or "--" in name:
            errors.append(f"invalid skill name: {name!r}")
            continue
        if name in names:
            errors.append(f"duplicate skill name: {name}")
        names.add(name)
        expected_dirs.add(name)
        expected_path = f"skills/{name}/SKILL.md"
        if path_value != expected_path:
            errors.append(f"{name}: path must be {expected_path!r}")
        if not isinstance(path_value, str) or path_value in paths:
            errors.append(f"{name}: missing or duplicate manifest path")
            continue
        paths.add(path_value)
        if not isinstance(description, str) or not 1 <= len(description) <= 1024:
            errors.append(f"{name}: description must be 1..1024 characters")
        if not isinstance(domain_ids, list) or not domain_ids:
            errors.append(f"{name}: domain_ids must be non-empty")
        else:
            for domain_id in domain_ids:
                if domain_id not in known_domains:
                    errors.append(f"{name}: unknown DISS domain {domain_id!r}")
        skill_path = root / path_value
        if not skill_path.is_file():
            errors.append(f"{name}: missing file {path_value}")
            continue
        try:
            metadata, body = _frontmatter(skill_path)
        except SkillCatalogError as exc:
            errors.append(str(exc))
            continue
        if set(metadata) != {"name", "description"}:
            errors.append(f"{name}: frontmatter must contain only name and description")
        if metadata.get("name") != name:
            errors.append(f"{name}: frontmatter name mismatch")
        if metadata.get("description") != description:
            errors.append(f"{name}: manifest description mismatch")
        if len(skill_path.read_text(encoding="utf-8").splitlines()) >= 500:
            errors.append(f"{name}: SKILL.md must remain under 500 lines")
        for heading in ("## When to use", "## Inputs to establish", "## Workflow", "## Deliverables", "## Quality checks", "## Boundaries"):
            if heading not in body:
                errors.append(f"{name}: missing section {heading!r}")
        if "allowed-tools:" in "\n".join(skill_path.read_text(encoding="utf-8").splitlines()[:10]):
            errors.append(f"{name}: tool permission frontmatter is not allowed in this catalogue")
    actual_dirs = {item.name for item in skills_dir.iterdir() if item.is_dir() and not item.name.startswith(".")}
    if actual_dirs != expected_dirs:
        errors.append(f"skill directories differ: missing={sorted(expected_dirs - actual_dirs)}, extra={sorted(actual_dirs - expected_dirs)}")
    if catalog.get("taxonomy_version") != taxonomy.get("version"):
        errors.append("catalog taxonomy_version differs from DISS taxonomy version")
    return errors

def main() -> int:
    errors = validate_catalog()
    if errors:
        print("SKILL CATALOG: FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"SKILL CATALOG: PASS ({EXPECTED_COUNT} packages; metadata, paths, domains and sections checked)")
    print("Scope: structural validation only; quality and runtime activation are not tested.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
