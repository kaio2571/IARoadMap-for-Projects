import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sandbox_capabilities as probe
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


class CgroupProbeTests(unittest.TestCase):
    def test_resolves_current_process_subtree_not_mount_root(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "cg"
            leaf = root / "user.slice" / "user-1000.slice" / "session.scope"
            leaf.mkdir(parents=True)
            (root / "cgroup.controllers").write_text("cpu memory pids")
            proc = Path(directory) / "self.cgroup"
            proc.write_text("0::/user.slice/user-1000.slice/session.scope\n")
            mounted, writable = probe._probe_cgroup_v2(
                cgroup_root=root, proc_cgroup=proc,
                access=lambda path, mode: Path(path) == leaf,
            )
            self.assertTrue(mounted)
            self.assertTrue(writable)

    def test_root_writable_does_not_override_non_delegated_leaf(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "cg"
            leaf = root / "user.slice" / "user-1000.slice"
            leaf.mkdir(parents=True)
            (root / "cgroup.controllers").write_text("cpu memory")
            proc = Path(directory) / "self.cgroup"
            proc.write_text("0::/user.slice/user-1000.slice\n")
            mounted, writable = probe._probe_cgroup_v2(
                cgroup_root=root, proc_cgroup=proc,
                access=lambda path, mode: Path(path) == root,
            )
            self.assertTrue(mounted)
            self.assertFalse(writable)

    def test_rejects_parent_traversal_in_cgroup_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "cg"
            root.mkdir()
            (root / "cgroup.controllers").write_text("cpu")
            proc = Path(directory) / "self.cgroup"
            proc.write_text("0::/../../outside\n")
            mounted, writable = probe._probe_cgroup_v2(
                cgroup_root=root, proc_cgroup=proc,
                access=lambda path, mode: True,
            )
            self.assertTrue(mounted)
            self.assertFalse(writable)


class HostProbeTests(unittest.TestCase):
    def test_probe_uses_bwrap_for_user_and_network_namespace_checks(self):
        with patch.object(probe.platform, "system", return_value="Linux"), \
             patch.object(probe.shutil, "which", return_value="/usr/bin/bwrap"), \
             patch.object(probe, "_run_probe", side_effect=[
                 (0, "bubblewrap 0.10"), (0, ""), (0, ""),
             ]) as run, \
             patch.object(probe, "_probe_cgroup_v2", return_value=(True, True)), \
             patch.object(probe, "_landlock_abi", return_value=7), \
             patch.object(Path, "is_file", return_value=True):
            result = probe.probe_linux_capabilities()
        self.assertTrue(result.user_namespace_probe)
        self.assertTrue(result.network_namespace_probe)
        self.assertEqual(run.call_count, 3)
        self.assertEqual(run.call_args_list[1].args[0][0], "/usr/bin/bwrap")
        self.assertIn("--unshare-user", run.call_args_list[1].args[0])
        self.assertIn("--unshare-net", run.call_args_list[2].args[0])

    def test_missing_bwrap_skips_namespace_probes(self):
        with patch.object(probe.platform, "system", return_value="Linux"), \
             patch.object(probe.shutil, "which", return_value=None), \
             patch.object(probe, "_run_probe") as run, \
             patch.object(probe, "_probe_cgroup_v2", return_value=(True, True)), \
             patch.object(probe, "_landlock_abi", return_value=7), \
             patch.object(Path, "is_file", return_value=True):
            result = probe.probe_linux_capabilities()
        self.assertFalse(result.user_namespace_probe)
        self.assertFalse(result.network_namespace_probe)
        run.assert_not_called()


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
            self.assertEqual(plan.execution_state, "PLAN_ONLY_NOT_EXECUTABLE")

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
