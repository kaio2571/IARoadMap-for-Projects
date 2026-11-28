import tempfile
import unittest
from pathlib import Path

from sandbox_capabilities import (
    SandboxCapabilities, SandboxProfile, SandboxUnavailable,
    compile_bwrap_plan,
)


def all_capabilities(**overrides):
    values = dict(
        platform="Linux", bwrap_path="/usr/bin/bwrap", bwrap_version="0.10",
        user_namespace_probe=True, landlock_abi=6, seccomp_available=True,
        cgroup_v2_mounted=True, cgroup_v2_writable=True,
        network_namespace_probe=True, probe_errors=(),
    )
    values.update(overrides)
    return SandboxCapabilities(**values)


class SandboxPlanTests(unittest.TestCase):
    def test_missing_bwrap_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "source", root / "output"
            source.mkdir(); output.mkdir()
            profile = SandboxProfile("unit", str(source), str(output), ("/usr/bin/python3", "-V"))
            with self.assertRaises(SandboxUnavailable):
                compile_bwrap_plan(all_capabilities(bwrap_path=None, bwrap_version=None), profile)

    def test_missing_landlock_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "source", root / "output"
            source.mkdir(); output.mkdir()
            profile = SandboxProfile("unit", str(source), str(output), ("/usr/bin/python3", "-V"))
            with self.assertRaises(SandboxUnavailable):
                compile_bwrap_plan(all_capabilities(landlock_abi=None), profile)

    def test_missing_cgroup_delegation_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "source", root / "output"
            source.mkdir(); output.mkdir()
            profile = SandboxProfile("unit", str(source), str(output), ("/usr/bin/python3", "-V"))
            with self.assertRaises(SandboxUnavailable):
                compile_bwrap_plan(all_capabilities(cgroup_v2_writable=False), profile)

    def test_non_linux_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "source", root / "output"
            source.mkdir(); output.mkdir()
            profile = SandboxProfile("unit", str(source), str(output), ("/usr/bin/python3", "-V"))
            with self.assertRaises(SandboxUnavailable):
                compile_bwrap_plan(all_capabilities(platform="Darwin"), profile)

    def test_compiles_offline_readonly_source_plan(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "source", root / "output"
            source.mkdir(); output.mkdir()
            profile = SandboxProfile("unit", str(source), str(output), ("/usr/bin/python3", "-V"))
            plan = compile_bwrap_plan(all_capabilities(), profile)
            self.assertEqual(plan.backend, "bubblewrap")
            self.assertIn("--ro-bind", plan.argv)
            self.assertIn("--unshare-net", plan.argv)
            self.assertIn("/workspace/source", plan.argv)
            self.assertIn("/workspace/output", plan.argv)
            self.assertIn("landlock", plan.external_controls_required)
            self.assertNotIn("landlock", plan.bwrap_controls)

    def test_rejects_nested_source_and_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            output = source / "output"
            source.mkdir(); output.mkdir()
            profile = SandboxProfile("unit", str(source), str(output), ("/usr/bin/python3", "-V"))
            with self.assertRaises(ValueError):
                compile_bwrap_plan(all_capabilities(), profile)

    def test_rejects_relative_executable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "source", root / "output"
            source.mkdir(); output.mkdir()
            profile = SandboxProfile("unit", str(source), str(output), ("python3", "-V"))
            with self.assertRaises(ValueError):
                compile_bwrap_plan(all_capabilities(), profile)

    def test_network_enabled_profile_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, output = root / "source", root / "output"
            source.mkdir(); output.mkdir()
            profile = SandboxProfile(
                "network", str(source), str(output), ("/usr/bin/python3", "-V"),
                network_enabled=True,
            )
            with self.assertRaises(SandboxUnavailable):
                compile_bwrap_plan(all_capabilities(), profile)


if __name__ == "__main__":
    unittest.main()
