#!/usr/bin/env python3
"""Install the Firefox Native Messaging manifest and local read-only config."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import stat

from native_messaging_host import HOST_NAME


def install(project_root: Path, extension_id: str, *,
            home: Path | None = None, xdg_config_home: Path | None = None,
            host_script: Path | None = None) -> tuple[Path, Path]:
    home = Path.home() if home is None else home
    config_home = (Path(os.environ.get("XDG_CONFIG_HOME", home / ".config"))
                   if xdg_config_home is None else xdg_config_home)
    root = project_root.expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError("project root must be a directory")
    if not extension_id or any(ch.isspace() for ch in extension_id):
        raise ValueError("extension ID must be a non-empty token")

    script = (Path(__file__).resolve().with_name("native_messaging_host.py")
              if host_script is None else host_script.resolve(strict=True))
    script.chmod(script.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    native_dir = home / ".mozilla" / "native-messaging-hosts"
    native_dir.mkdir(parents=True, exist_ok=True)
    config_dir = config_home / "browser-repository-bridge"
    config_dir.mkdir(parents=True, exist_ok=True)

    native_manifest = native_dir / f"{HOST_NAME}.json"
    config_file = config_dir / "config.json"
    native_payload = {
        "name": HOST_NAME,
        "description": "Read-only Browser Repository Bridge prototype",
        "path": str(script),
        "type": "stdio",
        "allowed_extensions": [extension_id],
    }
    config_payload = {
        "allowed_extensions": [extension_id],
        "project_root": str(root),
    }
    native_manifest.write_text(json.dumps(native_payload, indent=2) + "\n", encoding="utf-8")
    config_file.write_text(json.dumps(config_payload, indent=2) + "\n", encoding="utf-8")
    config_file.chmod(0o600)
    return native_manifest, config_file


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--extension-id", default="browser-repository-bridge@kaio.dev")
    args = parser.parse_args()
    native_manifest, config_file = install(args.project_root, args.extension_id)
    print(f"Native Messaging manifest: {native_manifest}")
    print(f"Local bridge config: {config_file}")
    print("Restart Firefox before testing the extension.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
