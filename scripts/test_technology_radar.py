import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/technology-radar/scripts/radar.py"


class RadarTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.index = self.home / "user/config.yaml"
        self.root = self.home / "Books/TechnologyRadar"
        (self.home / "Books/.git").mkdir(parents=True)
        self.cwd = self.home / "project/src"
        self.cwd.mkdir(parents=True)

    def cli(self, *args, fail=False):
        proc = subprocess.run([sys.executable, "-B", "-X", "utf8", SCRIPT,
                               "--index", self.index, *args], cwd=self.cwd,
                              capture_output=True, encoding="utf-8")
        self.assertEqual(proc.returncode, 2 if fail else 0, proc.stderr)
        if not fail:
            return json.loads(proc.stdout)

    def test_setup_and_switch(self):
        self.assertEqual(self.cli("show")["suggested_root"], str(self.root))
        self.assertFalse(self.index.exists())
        self.cli("init")
        self.assertTrue((self.root / "radar/techniques").is_dir())
        self.cli("update", "--field", "report.reading_budget_minutes", "--value", "60")
        other = self.home / "另一个 目录"
        self.cli("init", "--root", other)
        self.assertEqual(self.cli("show")["root"], str(other))
        self.cli("link", "--root", self.root)
        self.assertEqual(self.cli("show")["config"]["report"]["reading_budget_minutes"], 60)

    def test_protect_existing_data(self):
        self.cli("init")
        before = self.index.read_bytes()
        config = self.root / "config.yaml"
        original = config.read_bytes()
        profile = self.root / "profile.md"
        profile.write_text("user notes")
        self.cli("init", "--root", self.root, fail=True)
        self.cli("init", "--root", self.home / "Books", fail=True)
        self.cli("link", "--root", self.cwd, fail=True)
        for value in ("-1", "0", "false", "text"):
            self.cli("update", "--field", "report.reading_budget_minutes", "--value", value, fail=True)
        self.assertEqual(config.read_bytes(), original)
        self.assertEqual(profile.read_text(), "user notes")
        self.assertEqual(self.index.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
