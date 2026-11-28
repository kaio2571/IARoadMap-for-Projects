import os
import sys
import tempfile
import unittest
from pathlib import Path

from constrained_test_runner import (
    CommandProfile, ConstrainedTestRunner, RunnerError,
)


class ConstrainedRunnerTests(unittest.TestCase):
    def test_unknown_profile_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            runner = ConstrainedTestRunner(directory, runner_id="ci-runner")
            with self.assertRaises(RunnerError):
                runner.run("arbitrary-shell")

    def test_profile_requires_absolute_executable(self):
        with tempfile.TemporaryDirectory() as directory:
            profile = CommandProfile("bad", ("python", "-V"))
            with self.assertRaises(RunnerError):
                ConstrainedTestRunner(directory, runner_id="ci", profiles={"bad": profile})

    def test_profile_mapping_must_match_profile_id(self):
        with tempfile.TemporaryDirectory() as directory:
            profile = CommandProfile("different", (sys.executable, "-V"))
            with self.assertRaises(RunnerError):
                ConstrainedTestRunner(directory, runner_id="ci", profiles={"key": profile})

    def test_runner_id_must_be_token(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(RunnerError):
                ConstrainedTestRunner(directory, runner_id="not valid")

    def test_executes_only_fixed_profile(self):
        with tempfile.TemporaryDirectory() as directory:
            profile = CommandProfile("version", (sys.executable, "--version"))
            runner = ConstrainedTestRunner(
                directory, runner_id="ci", profiles={"version": profile}
            )
            result = runner.run("version")
            self.assertEqual(result.exit_code, 0)
            self.assertIn(b"Python", result.stdout + result.stderr)
            self.assertFalse(result.timed_out)

    def test_reports_workspace_mutation(self):
        with tempfile.TemporaryDirectory() as directory:
            profile = CommandProfile(
                "write-file",
                (sys.executable, "-c", "from pathlib import Path; Path('created').write_text('x')"),
            )
            runner = ConstrainedTestRunner(
                directory, runner_id="ci", profiles={"write-file": profile}
            )
            result = runner.run("write-file")
            self.assertEqual(result.exit_code, 0)
            self.assertTrue(result.workspace_digest.startswith("CHANGED:"))
            self.assertTrue((Path(directory) / "created").exists())

    def test_timeout_kills_process_group(self):
        with tempfile.TemporaryDirectory() as directory:
            profile = CommandProfile(
                "slow", (sys.executable, "-c", "import time; time.sleep(5)"),
                timeout_seconds=1, cpu_seconds=2,
            )
            runner = ConstrainedTestRunner(
                directory, runner_id="ci", profiles={"slow": profile}
            )
            result = runner.run("slow")
            self.assertTrue(result.timed_out)
            self.assertEqual(result.exit_code, 124)

    def test_nonexistent_workspace_rejected(self):
        with self.assertRaises(FileNotFoundError):
            ConstrainedTestRunner("/path/that/does/not/exist", runner_id="ci")


    def test_output_is_bounded_during_capture(self):
        with tempfile.TemporaryDirectory() as directory:
            profile = CommandProfile(
                "large-output",
                (sys.executable, "-c", "import sys; sys.stdout.write('x' * 200000); sys.stderr.write('y' * 200000)"),
                max_output_bytes=4096,
            )
            runner = ConstrainedTestRunner(
                directory, runner_id="ci", profiles={"large-output": profile}
            )
            result = runner.run("large-output")
            self.assertEqual(len(result.stdout), 4096)
            self.assertEqual(len(result.stderr), 4096)
            self.assertTrue(result.stdout_truncated)
            self.assertTrue(result.stderr_truncated)

    def test_successful_runner_observation_contains_snapshot_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "input.txt").write_text("stable", encoding="utf-8")
            profile = CommandProfile("noop", (sys.executable, "-c", "pass"))
            runner = ConstrainedTestRunner(
                directory, runner_id="ci", profiles={"noop": profile}
            )
            result = runner.run("noop")
            self.assertEqual(len(result.workspace_digest), 64)
            self.assertEqual(result.exit_code, 0)


if __name__ == "__main__":
    unittest.main()
