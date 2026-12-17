"""Run with python -m unittest discover -s tests."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "papersmart-zotero"
SCRIPT = SKILL / "scripts" / "install_cnki.py"
NAME = "CNKI Search.js"
BASE = b'{"translatorID":"9b2409a0-34b1-480c-a9e0-1bda74eadcd7"}\nvar exports = {scrapeMain};'


class InstallTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "模拟库 with spaces" / "translators"
        self.folder.mkdir(parents=True)
        self.base = self.folder / "CNKI.js"
        self.base.write_bytes(BASE)
        self.target = self.folder / NAME

    def invoke(self, *args, ok=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.folder), *args],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)
        return result.stdout

    def test_check_and_idempotent_install(self):
        self.assertIn("Ready", self.invoke())
        self.assertFalse(self.target.exists())
        self.invoke("--install")
        self.assertEqual(self.target.read_bytes(), (SKILL / "assets" / NAME).read_bytes())
        self.assertIn("Already", self.invoke("--install"))
        self.assertEqual(self.base.read_bytes(), BASE)

    def test_preserve_equivalent_windows_copy(self):
        data = (SKILL / "assets" / NAME).read_bytes()
        other = data.replace(b"\r\n", b"\n") if b"\r\n" in data else data.replace(b"\n", b"\r\n")
        self.target.write_bytes(other)
        before = self.target.read_bytes()
        self.assertIn("Already", self.invoke("--install"))
        self.assertEqual(self.target.read_bytes(), before)

    def test_reject_missing_or_incompatible_base(self):
        self.base.unlink()
        self.invoke("--install", ok=False)
        for bad in [b"{}", BASE.replace(b"9b2409a0", b"00000000"), BASE.replace(b"scrapeMain", b"other")]:
            self.base.write_bytes(bad)
            self.invoke("--install", ok=False)
        self.assertFalse(self.target.exists())

    def test_preserve_conflicts(self):
        self.target.write_bytes(b"custom")
        self.invoke("--install", ok=False)
        self.assertEqual(self.target.read_bytes(), b"custom")

    def test_reject_another_filename_with_same_id(self):
        (self.folder / "other.js").write_bytes((SKILL / "assets" / NAME).read_bytes())
        self.invoke("--install", ok=False)
        self.assertFalse(self.target.exists())
