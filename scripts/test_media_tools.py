"""Offline regressions for local tools. Use synthetic inputs and intercept all API traffic."""
import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

SKILLS = Path(__file__).resolve().parents[1] / "skills"
sys.path.insert(0, str(SKILLS / "id-photo-maker/scripts"))
import credential_store
import generate_via_liblib
from id_photo_common import resolve_page_preset, resolve_size_spec
from render_print_sheet import build_page_layout


class MediaTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env_file = self.root / "shared.env"
        self.photos = self.root / "photos"
        self.photos.mkdir()
        for index, color in enumerate(("red", "blue")):
            Image.new("RGB", (96, 72), color).save(self.photos / f"{index}.png")

    def command(self, *args, env=None):
        return subprocess.run(args, cwd=self.root, capture_output=True, timeout=40,
                              text=True, encoding="utf-8", errors="replace", env=env)

    def credentials(self, *options):
        args = generate_via_liblib.build_parser().parse_args([
            "text2img", "--output-dir", str(self.root), "--env-file", str(self.env_file), *options])
        return generate_via_liblib.resolve_credentials(args)[:2]

    @patch.dict(os.environ, LIBLIB_ACCESS_KEY="env-ak", LIBLIB_SECRET_KEY="env-sk")
    def test_preflight_and_generation_use_same_pair(self):
        self.assertEqual(self.credentials(), ("env-ak", "env-sk"))
        credential_store.write_credentials("file-ak", "file-sk", self.env_file)
        self.assertEqual(credential_store.read_credentials(self.env_file), ("file-ak", "file-sk"))
        self.assertEqual(self.credentials(), ("file-ak", "file-sk"))
        self.assertEqual(self.credentials("--access-key", "a", "--secret-key", "b"), ("a", "b"))

    @patch.dict(os.environ, LIBLIB_ACCESS_KEY="env-ak", LIBLIB_SECRET_KEY="env-sk")
    def test_incomplete_pairs_never_mix(self):
        with self.assertRaisesRegex(SystemExit, "SECRET_KEY"):
            self.credentials("--access-key", "a")
        self.env_file.write_text("LIBLIB_SECRET_KEY=file-sk\n")
        with self.assertRaisesRegex(SystemExit, "ACCESS_KEY"):
            self.credentials()

    def test_shared_env_preserves_other_lines(self):
        unrelated = b"\xef\xbb\xbf# shared\r\nOTHER=x\r\n\r\n"
        self.env_file.write_bytes(unrelated + b"LIBLIB_ACCESS_KEY=old\r\nLIBLIB_SECRET_KEY=old\r\n")
        credential_store.write_credentials("new", "secret", self.env_file)
        self.assertEqual(credential_store.read_credentials(self.env_file), ("new", "secret"))
        credential_store.clear_credentials(self.env_file)
        self.assertEqual(self.env_file.read_bytes(), unrelated)

    def test_print_capacity(self):
        page = resolve_page_preset("6inch")
        size = resolve_size_spec("40x35mm")
        self.assertEqual(build_page_layout(size, page, 6)["copies"], 6)
        with self.assertRaisesRegex(ValueError, "6"):
            build_page_layout(size, page, 12)
        with self.assertRaisesRegex(ValueError, "fit"):
            build_page_layout(resolve_size_spec("180x105mm"), page, None)

    @unittest.skipUnless(shutil.which("pwsh"), "requires PowerShell 7")
    def test_failed_sheet_is_not_indexed(self):
        wrapper = SKILLS / "photo-selector/scripts/make_contact_sheets.ps1"
        for i in (0, 1):
            Image.new("RGB", (80, 60), "white").save(self.photos / f"{i}.jpg")
        (self.photos / "2.jpg").write_bytes(b"broken")
        env = {**os.environ, "PHOTO_SELECTOR_PYTHON": sys.executable}
        out = self.root / "sheets"
        result = self.command("pwsh", "-NoProfile", "-File", wrapper, self.photos, out,
                              "2", "1", "160", "120", env=env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("2.jpg", result.stderr)
        index = (out / "index.txt").read_text(encoding="utf-8-sig")
        self.assertIn("0.jpg - 1.jpg", index)
        self.assertNotIn("sheet_02", index)
        self.assertTrue((out / "sheet_01.jpg").is_file())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires ffmpeg/ffprobe")
    def test_failed_gif_replacement_keeps_old_output(self):
        gif = self.root / "demo.gif"
        gif.write_bytes(b"previous")
        args = [sys.executable, "-B", SKILLS / "record-browser-gif/scripts/encode_gif.py",
                self.photos, gif, "--force"]
        result = self.command(*args, "--max-bytes", "1")
        self.assertIn("--max-bytes", result.stderr)
        self.assertEqual(gif.read_bytes(), b"previous")
        result = self.command(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["sourceFrames"], 2)
        with Image.open(gif) as image:
            self.assertGreaterEqual(image.n_frames, 2)

    @unittest.skipUnless(shutil.which("node"), "requires Node with TypeScript support")
    def test_qwen_offline_downloads(self):
        driver = """
        let requests = 0;
        global.fetch = async (url, options) => {
          if (options?.method === 'POST') {
            if (++requests > 1) throw new Error('unexpected repeat');
            const results = ['first', 'second'].map(x => ({url: 'https://fake.invalid/'+x+'?sig=PRIVATE'}));
            return Response.json({output: {results}});
          }
          if (url.includes('second')) {
            if (process.env.MODE === 'error') return new Response('', {status:503});
            if (process.env.MODE === 'bad') return new Response('not an image');
            if (process.env.MODE === 'size') return new Response(Buffer.from(process.env.SMALL, 'base64'));
          }
          return new Response(Buffer.from(process.env.PNG, 'base64'));
        };
        require(process.argv[1]);
        """
        script = SKILLS / "qwen-image-generator/scripts/generate_qwen_image.ts"
        encoded = base64.b64encode((self.photos / "0.png").read_bytes()).decode()
        small = self.root / "small.png"
        Image.new("RGB", (12, 9)).save(small)
        for mode, requested, saved, verified in [
            ("few", 4, 2, 2), ("bad", 2, 1, 1), ("error", 2, 1, 1),
            ("size", 2, 2, 1), ("ok", 2, 2, 2)
        ]:
            with self.subTest(mode=mode):
                payload = {"prompt": "demo", "size": "96x72", "count": requested, "outputPath": mode}
                arg = "--payload-base64=" + base64.b64encode(json.dumps(payload).encode()).decode()
                env = {**os.environ, "MODE": mode, "QWEN_IMAGE_API_KEY": "dummy", "PNG": encoded,
                       "SMALL": base64.b64encode(small.read_bytes()).decode(),
                       "QWEN_IMAGE_PYTHON": sys.executable}
                result = self.command("node", "--experimental-strip-types", "-e", driver, script, arg, env=env)
                self.assertNotIn("PRIVATE", result.stdout + result.stderr)
                self.assertEqual(result.returncode == 0, mode == "ok", result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual((report["requested"], report["returned"]), (requested, 2))
                self.assertEqual(len(report["savedFiles"]), saved)
                self.assertEqual(report["verified"], verified)
                for file in report["savedFiles"]:
                    with Image.open(file) as image:
                        image.load()


if __name__ == "__main__":
    unittest.main()
