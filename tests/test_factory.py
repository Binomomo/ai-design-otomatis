import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from factory.build import PRODUCTS, build

class FactoryTests(unittest.TestCase):
    def test_build_creates_catalog_pages_and_bundle(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "dist"
            bundle = build(output)
            self.assertTrue(bundle.is_file())
            catalog = json.loads((output / "catalog.json").read_text(encoding="utf-8"))
            self.assertEqual(len(catalog), len(PRODUCTS))
            self.assertGreaterEqual(len(catalog), 8)
            self.assertTrue((output / "index.html").is_file())
            self.assertTrue((output / "SELLER-LISTINGS.md").is_file())
            self.assertTrue((output / "QUALITY-CHECKLIST.md").is_file())
            for product in PRODUCTS:
                folder = output / product["slug"]
                self.assertTrue((folder / "cover.svg").is_file())
                self.assertTrue((folder / "index.html").is_file())
                self.assertTrue((folder / "README.md").is_file())
                self.assertTrue(any(folder.iterdir()))
            with zipfile.ZipFile(bundle) as archive:
                self.assertIsNone(archive.testzip())
                self.assertIn("index.html", archive.namelist())
                self.assertIn("catalog.json", archive.namelist())

    def test_csv_files_have_headers_and_content(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "dist"
            build(output)
            csv_files = list(output.rglob("*.csv"))
            self.assertGreaterEqual(len(csv_files), 10)
            for path in csv_files:
                self.assertGreater(path.stat().st_size, 30)
                self.assertGreaterEqual(len(path.read_text(encoding="utf-8-sig").splitlines()), 2)

    def test_product_slugs_are_unique(self):
        slugs = [p["slug"] for p in PRODUCTS]
        self.assertEqual(len(slugs), len(set(slugs)))

if __name__ == "__main__":
    unittest.main()
