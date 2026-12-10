import io
import json
import struct
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import native_messaging_host as host


def frame(payload: bytes) -> bytes:
    prefix = struct.pack("<I" if sys.byteorder == "little" else ">I", len(payload))
    return prefix + payload


class NativeMessagingFramingTests(unittest.TestCase):
    def test_reads_and_writes_utf8_frame(self):
        payload = '{"message":"olá"}'.encode()
        source = io.BytesIO(frame(payload))
        self.assertEqual(host.read_frame(source), payload)
        output = io.BytesIO()
        host.write_frame(output, payload)
        self.assertEqual(output.getvalue(), frame(payload))

    def test_clean_eof_returns_none(self):
        self.assertIsNone(host.read_frame(io.BytesIO(b"")))

    def test_rejects_partial_header(self):
        with self.assertRaises(host.BridgeError) as caught:
            host.read_frame(io.BytesIO(b"\x01\x00"))
        self.assertEqual(caught.exception.code, "INVALID_FRAME")

    def test_rejects_oversized_frame_before_reading_body(self):
        header = struct.pack("<I" if sys.byteorder == "little" else ">I",
                             host.MAX_MESSAGE_BYTES + 1)
        with self.assertRaises(host.BridgeError) as caught:
            host.read_frame(io.BytesIO(header))
        self.assertEqual(caught.exception.code, "SIZE_LIMIT")

    def test_rejects_truncated_body(self):
        with self.assertRaises(host.BridgeError) as caught:
            host.read_frame(io.BytesIO(frame(b"long")[:-1]))
        self.assertEqual(caught.exception.code, "INVALID_FRAME")


class RequestPolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.config = {
            "allowed_origins": ["moz-extension://bridge@example.invalid"],
            "project_root": str(self.root),
        }
        self.request = {
            "protocol": host.PROTOCOL,
            "kind": "request",
            "request_id": "req-1",
            "operation": "project.status",
            "args": {},
        }

    def tearDown(self):
        self.temp.cleanup()

    def invoke(self, *, origin=None, request=None, git_value=None):
        if git_value is None:
            git_value = lambda _root, *args: {
                ("rev-parse", "--verify", "HEAD"): "abc123",
                ("status", "--porcelain=v1", "--untracked-files=no"): "",
            }.get(args)
        return host.handle_request(
            json.dumps(self.request if request is None else request).encode(),
            caller_identity=origin or self.config["allowed_origins"][0],
            config=self.config,
            git_value=git_value,
        )

    def test_allows_only_configured_extension_origin(self):
        with self.assertRaises(host.BridgeError) as caught:
            self.invoke(origin="https://hostile.example")
        self.assertEqual(caught.exception.code, "ORIGIN_NOT_ALLOWED")

    def test_rejects_unknown_operation(self):
        request = dict(self.request, operation="repo.read")
        with self.assertRaises(host.BridgeError) as caught:
            self.invoke(request=request)
        self.assertEqual(caught.exception.code, "CAPABILITY_DENIED")

    def test_rejects_extra_envelope_fields(self):
        request = dict(self.request, session_id="forged")
        with self.assertRaises(host.BridgeError) as caught:
            self.invoke(request=request)
        self.assertEqual(caught.exception.code, "INVALID_ENVELOPE")

    def test_project_status_is_read_only_and_does_not_return_absolute_path(self):
        result = self.invoke()
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["request_id"], "req-1")
        self.assertEqual(result["result"]["root_display_name"], self.root.name)
        self.assertEqual(result["result"]["git_head"], "abc123")
        self.assertEqual(result["result"]["dirty_state"], "clean")
        self.assertNotIn(str(self.root), json.dumps(result))
        self.assertTrue(result["limits"]["read_only"])

    def test_git_unavailable_is_reported_as_unknown_not_clean(self):
        result = self.invoke(git_value=lambda _root, *args: None)
        self.assertEqual(result["result"]["dirty_state"], "unknown")
        self.assertIsNone(result["result"]["git_head"])

    def test_git_probe_disables_repo_fsmonitor_and_hooks(self):
        with patch.object(host.subprocess, "run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = b"abc123"
            host._git_value(self.root, "rev-parse", "--verify", "HEAD")
        argv = run.call_args.args[0]
        self.assertIn("core.fsmonitor=false", argv)
        self.assertIn("core.hooksPath=/dev/null", argv)
        self.assertFalse(run.call_args.kwargs["shell"])
        self.assertEqual(run.call_args.kwargs["env"]["GIT_CONFIG_NOSYSTEM"], "1")

    def test_rejects_non_object_json(self):
        with self.assertRaises(host.BridgeError) as caught:
            host.handle_request(b"[]", caller_identity=self.config["allowed_origins"][0],
                                config=self.config)
        self.assertEqual(caught.exception.code, "INVALID_ENVELOPE")


if __name__ == "__main__":
    unittest.main()
