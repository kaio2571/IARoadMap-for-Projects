#!/usr/bin/env python3
"""Read-only Native Messaging spike for Browser–Repository Bridge.

This is a transport/vertical-slice prototype, not a production agent.
Only project.status is exposed. No filesystem paths are accepted from requests.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
from datetime import datetime, timezone
from typing import BinaryIO, Callable


PROTOCOL = "ba-bridge/0"
MAX_MESSAGE_BYTES = 1024 * 1024
HOST_NAME = "com.kaio.browser_repository_bridge"


class BridgeError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _length_struct() -> struct.Struct:
    return struct.Struct("<I" if sys.byteorder == "little" else ">I")


def read_frame(stream: BinaryIO, *, max_bytes: int = MAX_MESSAGE_BYTES) -> bytes | None:
    header = stream.read(4)
    if header == b"":
        return None
    if len(header) != 4:
        raise BridgeError("INVALID_FRAME", "incomplete message length")
    (length,) = _length_struct().unpack(header)
    if length == 0 or length > max_bytes:
        raise BridgeError("SIZE_LIMIT", "message length is outside the allowed range")
    chunks = bytearray()
    while len(chunks) < length:
        part = stream.read(length - len(chunks))
        if not part:
            raise BridgeError("INVALID_FRAME", "message body ended prematurely")
        chunks.extend(part)
    return bytes(chunks)


def write_frame(stream: BinaryIO, payload: bytes, *, max_bytes: int = MAX_MESSAGE_BYTES) -> None:
    if not payload or len(payload) > max_bytes:
        raise BridgeError("SIZE_LIMIT", "response length is outside the allowed range")
    stream.write(_length_struct().pack(len(payload)))
    stream.write(payload)
    stream.flush()


def load_config(path: Path) -> dict:
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise BridgeError("CONFIG_UNAVAILABLE", "local bridge configuration is unavailable") from exc
    if not isinstance(config, dict):
        raise BridgeError("INVALID_CONFIG", "configuration must be an object")
    origins = config.get("allowed_origins", [])
    extensions = config.get("allowed_extensions", [])
    root = config.get("project_root")
    if (not isinstance(origins, list) or not isinstance(extensions, list)
            or any(not isinstance(item, str) or not item for item in origins + extensions)
            or not (origins or extensions)):
        raise BridgeError("INVALID_CONFIG", "an explicit allowed origin or extension ID is required")
    if not isinstance(root, str) or not root:
        raise BridgeError("INVALID_CONFIG", "project_root must be a non-empty string")
    return config


def _git_value(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "-c", "core.fsmonitor=false",
             "-c", "core.hooksPath=/dev/null", *args],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, check=False, timeout=2,
            shell=False, env={
                "PATH": os.defpath, "LANG": "C", "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull, "GIT_OPTIONAL_LOCKS": "0",
            },
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.decode("utf-8", "replace").strip()


def project_status(config: dict, *, git_value: Callable[..., str | None] = _git_value,
                   now: Callable[[], datetime] = lambda: datetime.now(timezone.utc)) -> dict:
    try:
        root = Path(config["project_root"]).expanduser().resolve(strict=True)
    except (OSError, RuntimeError, KeyError, TypeError) as exc:
        raise BridgeError("PROJECT_UNAVAILABLE", "configured project root is unavailable") from exc
    if not root.is_dir():
        raise BridgeError("PROJECT_UNAVAILABLE", "configured project root is not a directory")

    git_head = git_value(root, "rev-parse", "--verify", "HEAD")
    dirty_output = git_value(root, "status", "--porcelain=v1", "--untracked-files=no")
    dirty_state = "unknown" if dirty_output is None else ("dirty" if dirty_output else "clean")
    identity_material = os.fsencode(str(root))
    project_id = hashlib.sha256(identity_material).hexdigest()[:24]
    snapshot_material = f"{git_head or 'no-git'}\0{dirty_state}".encode()
    snapshot_id = hashlib.sha256(snapshot_material).hexdigest()
    return {
        "project_id": project_id,
        "root_display_name": root.name,
        "git_head": git_head,
        "dirty_state": dirty_state,
        "snapshot_id": snapshot_id,
        "manifest_digest": None,
        "created_at": now().astimezone(timezone.utc).isoformat(),
    }


def handle_request(raw: bytes, *, caller_identity: str, config: dict,
                   git_value: Callable[..., str | None] = _git_value) -> dict:
    # Chrome supplies chrome-extension://<id>; Firefox supplies the add-on ID.
    allowed = set(config.get("allowed_origins", [])) | set(config.get("allowed_extensions", []))
    if caller_identity not in allowed:
        raise BridgeError("ORIGIN_NOT_ALLOWED", "caller extension is not authorized")
    try:
        request = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise BridgeError("INVALID_ENVELOPE", "request must be UTF-8 JSON") from exc
    if not isinstance(request, dict):
        raise BridgeError("INVALID_ENVELOPE", "request must be an object")
    expected = {"protocol", "kind", "request_id", "operation", "args"}
    if set(request) != expected:
        raise BridgeError("INVALID_ENVELOPE", "request fields do not match the spike schema")
    if request["protocol"] != PROTOCOL or request["kind"] != "request":
        raise BridgeError("UNSUPPORTED_PROTOCOL", "unsupported protocol or message kind")
    request_id = request["request_id"]
    if not isinstance(request_id, str) or not request_id or len(request_id) > 128:
        raise BridgeError("INVALID_ENVELOPE", "request_id is invalid")
    if request["operation"] != "project.status" or request["args"] != {}:
        raise BridgeError("CAPABILITY_DENIED", "only project.status with empty args is available")
    return {
        "protocol": PROTOCOL,
        "kind": "response",
        "request_id": request_id,
        "status": "ok",
        "result": project_status(config, git_value=git_value),
        "provenance": {"source": "configured_local_project", "operation": "project.status"},
        "limits": {"read_only": True, "max_message_bytes": MAX_MESSAGE_BYTES},
        "warnings": ["transport spike; session nonce and full policy gate are not implemented"],
    }


def _config_path() -> Path:
    base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "browser-repository-bridge" / "config.json"


def main(argv: list[str] | None = None, stdin: BinaryIO | None = None,
         stdout: BinaryIO | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    stdin = sys.stdin.buffer if stdin is None else stdin
    stdout = sys.stdout.buffer if stdout is None else stdout
    # Chrome passes an origin (plus a Windows parent-window argument); Firefox
    # passes the manifest path followed by the add-on ID. Find only an exact
    # configured identity rather than relying on browser-specific argument order.
    try:
        config = load_config(_config_path())
        allowed = set(config.get("allowed_origins", [])) | set(config.get("allowed_extensions", []))
        caller_identity = next((arg for arg in argv if arg in allowed), "")
        if not caller_identity:
            raise BridgeError("ORIGIN_NOT_ALLOWED", "caller extension is not authorized")
        while True:
            raw = read_frame(stdin)
            if raw is None:
                return 0
            try:
                response = handle_request(raw, caller_identity=caller_identity, config=config)
            except BridgeError as exc:
                response = {
                    "protocol": PROTOCOL, "kind": "response", "request_id": None,
                    "status": "error", "error": {"code": exc.code, "message": str(exc)},
                }
            encoded = json.dumps(response, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
            write_frame(stdout, encoded)
    except BridgeError as exc:
        print(f"bridge host: {exc.code}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
