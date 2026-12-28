import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from factory.build import PRODUCTS, build

class FactoryTests(unittest.TestCase):
    def test_build_creates_all_products_and_bundle(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "dist"
            bundle = build(output)
            self.assertTrue(bundle.is_file())
            catalog = json.loads((output / "catalog.json").read_text(encoding="utf-8"))
            self.assertEqual(len(catalog), len(PRODUCTS))
            self.assertEqual(len(list(output.glob("*/README.md"))), len(PRODUCTS))
            with zipfile.ZipFile(bundle) as archive:
                bad_member = archive.testzip()
                self.assertIsNone(bad_member)
                self.assertIn("catalog.json", archive.namelist())

    def test_csv_files_are_not_empty(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "dist"
            build(output)
            csv_files = list(output.rglob("*.csv"))
            self.assertGreaterEqual(len(csv_files), 3)
            self.assertTrue(all(path.stat().st_size > 20 for path in csv_files))

if __name__ == "__main__":
    unittest.main()
