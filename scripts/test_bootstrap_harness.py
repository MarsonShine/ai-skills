"""Regression checks for required harness documents and non-destructive sync."""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from sync_global_input_policy import project


ENGINE = Path(__file__).resolve().parents[1] / "skills/bootstrap-harness/scripts/harness.py"
SUPPORT_FILES = (
    "docs/tasks/active.md",
    "docs/status.md",
    "docs/harness.md",
    ".github/pull_request_template.md",
)


class PersonalPolicyTests(unittest.TestCase):
    def test_refresh_preserves_surrounding_text_and_refuses_manual_edits(self):
        original = "# Existing\r\n\r\nKeep me.\r\n"
        installed = project(original, "First\n") + "Other notes\r\n"
        updated = project(installed, "Second\n")
        self.assertTrue(updated.startswith(original))
        self.assertTrue(updated.endswith("Other notes\r\n"))
        self.assertNotIn("First", updated)
        self.assertEqual(project(updated, "Second\n"), updated)
        for broken in (installed.replace("First", "Edited"), installed * 2):
            with self.assertRaises(ValueError):
                project(broken, "Second\n")


class HarnessFixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="harness-documents-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}

    def run_engine(self, command, *args):
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(ENGINE), command,
             "--root", str(self.root), *args],
            capture_output=True, text=True, encoding="utf-8", check=False, env=self.env,
        )


class AutomaticInitTests(HarnessFixture):
    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], env=self.env, check=True, capture_output=True)

    def assert_refused(self):
        result = self.run_engine("init", "--auto", "--write")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertFalse((self.root / "AGENTS.md").exists())

    def test_auto_refuses_non_git_directory(self):
        self.assert_refused()

    def test_auto_refuses_nested_path_and_hidden_untracked_work(self):
        self.git("init", "-q")
        self.git("config", "status.showUntrackedFiles", "no")
        self.root = self.root / "nested"
        self.root.mkdir()
        self.assert_refused()
        (self.root / "local.txt").write_text("work", encoding="utf-8")
        self.root = self.root.parent
        self.assert_refused()

    def test_auto_accepts_clean_unborn_repository_but_not_broken_index(self):
        self.git("init", "-q")
        index = self.root / ".git" / "index"
        index.write_bytes(b"broken")
        self.assert_refused()
        index.unlink()
        result = self.run_engine("init", "--auto", "--write")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / "AGENTS.md").is_file())

    def test_auto_refuses_submodules(self):
        self.git("init", "-q")
        self.git("init", "-q", "child")
        self.git("-C", "child", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "fixture", "--allow-empty")
        self.git("add", "child")
        self.root = self.root / "child"
        self.assert_refused()


class SupportDocumentTests(HarnessFixture):
    def setUp(self):
        super().setUp()
        result = self.run_engine("init", "--write")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_sync_checks_both_markers_before_any_write(self):
        agents = self.root / "AGENTS.md"
        copilot = self.root / ".github/copilot-instructions.md"
        original = copilot.read_text(encoding="utf-8")
        original_agents = agents.read_bytes()
        for path in (agents, copilot):
            for invalid in (original.replace(" v4 ", " v5 "),
                            original.replace("Working Agreement", "Edited"),
                            original + original, original.split("<!-- /harness:managed")[0]):
                with self.subTest(name=path.name, block=invalid[:40]):
                    path.write_text(invalid, encoding="utf-8")
                    before = (agents.read_bytes(), copilot.read_bytes())
                    self.assertNotEqual(self.run_engine("check").returncode, 0)
                    self.assertNotEqual(self.run_engine("sync", "--write").returncode, 0)
                    self.assertEqual((agents.read_bytes(), copilot.read_bytes()), before)
                    agents.write_bytes(original_agents)
                    copilot.write_text(original, encoding="utf-8")

    def test_sync_refuses_self_consistent_but_different_baseline(self):
        custom = "## Working Agreement\n\n- Keep custom content.\n"
        checksum = hashlib.sha256(custom.encode()).hexdigest()
        path = self.root / "AGENTS.md"
        for version in (2, 3, 4):
            block = f"<!-- harness:managed v{version} sha256:{checksum} -->\n{custom}<!-- /harness:managed -->\n"
            path.write_text(block, encoding="utf-8")
            self.assertNotEqual(self.run_engine("sync", "--write").returncode, 0)
            self.assertEqual(path.read_text(encoding="utf-8"), block)

    def test_upgrade_v2_preserves_project_bytes(self):
        # Published v2 body, independent of the current template.
        body = """## Working Agreement

- Keep one current task per working tree. Give independent concurrent tasks separate Git worktrees and distinct task IDs; a new chat in the same directory shares that directory's changes.
- Before editing, state the task's in-scope paths, out-of-scope work, and acceptance command.
- A change outside the declared scope is a scope violation: revert it or split it into a new task.
- Done means the acceptance command passed and its output is recorded. Code inspection is not evidence.
- For a parallel task, keep its ID, status and next action in the worktree-root `HANDOFF.md`. Check that tree with `closeout --worktree-task`. Archive its result before retiring the tree.
- The integrator owns `docs/status.md` and `docs/tasks/active.md`; single-task work keeps the existing workflow. A small single-task edit may report its acceptance check without a separate task card.
- Project facts belong in `README.md` and the `## Project` section. Do not copy commands into this block.
- This block is generated. Change the baseline and run `harness sync`; do not edit it by hand.
"""
        checksum = hashlib.sha256(body.encode()).hexdigest()
        block = f"<!-- harness:managed v2 sha256:{checksum} -->\n{body}<!-- /harness:managed -->"
        before = b"# Local\r\n\r\n"
        after = "\r\n\r\n## Project\r\n\r\n保留\r\n".encode()
        paths = [self.root / "AGENTS.md", self.root / ".github/copilot-instructions.md"]
        for path in paths:
            path.write_bytes(before + block.replace("\n", "\r\n").encode() + after)
        result = self.run_engine("check")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("warning", result.stdout)
        result = self.run_engine("sync", "--write")
        self.assertEqual(result.returncode, 0, result.stderr)
        for path in paths:
            data = path.read_bytes()
            self.assertTrue(data.startswith(before + b"<!-- harness:managed v4 "))
            self.assertTrue(data.endswith(after))
        self.assertEqual(self.run_engine("check").returncode, 0)

    def test_initialized_project_passes(self):
        result = self.run_engine("check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_check_rejects_each_missing_or_empty_document(self):
        for relative in SUPPORT_FILES:
            path = self.root / relative
            original = path.read_bytes()
            for state in ("missing", "empty"):
                with self.subTest(document=relative, state=state):
                    if state == "missing":
                        path.unlink()
                    else:
                        path.write_text(" \n", encoding="utf-8")
                    result = self.run_engine("check")
                    self.assertNotEqual(result.returncode, 0, result.stdout)
                    self.assertIn(relative, result.stdout.replace("\\", "/"))
                    self.assertIn(state, result.stdout)
                path.write_bytes(original)

    def test_sync_restores_documents_without_overwriting_project_content(self):
        for index, relative in enumerate(SUPPORT_FILES):
            path = self.root / relative
            if index % 2:
                path.write_text("\n", encoding="utf-8")
            else:
                path.unlink()
        result = self.run_engine("sync", "--write")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for relative in SUPPORT_FILES:
            self.assertTrue((self.root / relative).read_text(encoding="utf-8").strip())
        self.assertEqual(self.run_engine("check").returncode, 0)

        expected = {}
        for relative in SUPPORT_FILES:
            content = (f"# Project-owned {relative}\r\n\r\n"
                       "Keep task results, acceptance criteria and local commands.\r\n")
            expected[relative] = content.encode("utf-8")
            (self.root / relative).write_bytes(expected[relative])
        result = self.run_engine("sync", "--write")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for relative, content in expected.items():
            self.assertEqual((self.root / relative).read_bytes(), content)

    def test_sync_dry_run_preserves_missing_and_existing_documents(self):
        missing = self.root / SUPPORT_FILES[0]
        missing.unlink()
        before = {p.relative_to(self.root): p.read_bytes()
                  for p in self.root.rglob("*") if p.is_file()}
        result = self.run_engine("sync")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        after = {p.relative_to(self.root): p.read_bytes()
                 for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        self.assertFalse(missing.exists())


if __name__ == "__main__":
    unittest.main()
