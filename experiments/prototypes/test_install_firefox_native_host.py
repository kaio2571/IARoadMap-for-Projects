import json
import stat
import tempfile
import unittest
from pathlib import Path

from install_firefox_native_host import install
from native_messaging_host import HOST_NAME


class FirefoxNativeHostInstallerTests(unittest.TestCase):
    def test_generates_allowlisted_manifest_and_private_config(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            home = base / "home"
            config_home = base / "config"
            project = base / "project"
            project.mkdir()
            host_script = base / "native_messaging_host.py"
            host_script.write_text("#!/usr/bin/env python3\n", encoding="utf-8")

            manifest_path, config_path = install(
                project, "bridge@example.invalid", home=home,
                xdg_config_home=config_home, host_script=host_script,
            )
            manifest = json.loads(manifest_path.read_text())
            config = json.loads(config_path.read_text())

            self.assertEqual(manifest["name"], HOST_NAME)
            self.assertEqual(manifest["allowed_extensions"], ["bridge@example.invalid"])
            self.assertEqual(manifest["path"], str(host_script.resolve()))
            self.assertEqual(config["allowed_extensions"], ["bridge@example.invalid"])
            self.assertEqual(config["project_root"], str(project.resolve()))
            self.assertEqual(stat.S_IMODE(config_path.stat().st_mode), 0o600)
            self.assertTrue(host_script.stat().st_mode & stat.S_IXUSR)

    def test_rejects_nonexistent_project_root(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(FileNotFoundError):
                install(Path(directory) / "missing", "bridge@example.invalid",
                        home=Path(directory) / "home",
                        xdg_config_home=Path(directory) / "config")


if __name__ == "__main__":
    unittest.main()
