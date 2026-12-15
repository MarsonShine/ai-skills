"""Exercise the --projects CLI with isolated runtime and override distributions."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class DistributionTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        root = Path(workspace.name)
        self.ms, self.books = root / "ms", root / "books"
        runtime = "csharp-dotnet-code-checklist"
        shutil.copytree(Path(__file__).resolve().parents[1] / "skills" / runtime,
                        self.ms / ".github/skills" / runtime, ignore=shutil.ignore_patterns("evals"))
        self.override = self.books / ".github/skills/translate-tech-en-zh/SKILL.md"
        self.override.parent.mkdir(parents=True)
        self.header = "---\nname: translate-tech-en-zh\ndescription: Project translation\n---\n"
        self.override.write_text(self.header + "Keep all code comments unchanged.\n", encoding="utf8")

    def check(self, ms):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(Path(__file__).with_name("check_skill_catalog.py")),
             "--projects", str(ms), str(self.books)],
            capture_output=True, text=True, encoding="utf8", check=False,
        )

    def test_valid_runtime_and_custom_override(self):
        result = self.check(self.ms)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_duplicate_must_not_replace_the_runtime_target(self):
        for target in (self.books, self.ms / ".." / self.books.name):
            with self.subTest(target=target):
                result = self.check(target)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("distinct", result.stderr + result.stdout)

    def test_metadata_alone_cannot_override_instructions(self):
        for empty in ("", " \n<!-- draft -->\n"):
            with self.subTest(body=empty):
                self.override.write_text(self.header + empty, encoding="utf8")
                result = self.check(self.ms)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("empty body", result.stdout)


if __name__ == "__main__":
    unittest.main()
