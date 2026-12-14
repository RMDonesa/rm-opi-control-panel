"""The page and its scripts load before sign-in, so they must not list home network addresses."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRIVATE = re.compile(r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b")


class TestNoPrivateIps(unittest.TestCase):
    def test_public_files(self):
        files = [ROOT / "templates/index.html", *(ROOT / "static/js").glob("*.js"), ROOT / "static/sw.js"]
        found = [f"{f.name}: {ip}" for f in files for ip in PRIVATE.findall(f.read_text(encoding="utf-8"))]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
