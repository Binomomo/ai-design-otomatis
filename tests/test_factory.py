import json, shutil, tempfile, unittest, zipfile
from pathlib import Path
from factory.build import PRODUCTS, build

class FactoryTests(unittest.TestCase):
    def test_only_three_requested_product_types(self):
        self.assertEqual({p["slug"] for p in PRODUCTS}, {"ai-video-studio", "ai-design-studio", "design-template-pack"})

    def test_local_files_without_html_catalog(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "dist"
            bundle = build(output)
            self.assertTrue(bundle.is_file())
            self.assertTrue((output / "OPEN-ME.md").is_file())
            catalog = json.loads((output / "catalog.json").read_text(encoding="utf-8"))
            self.assertEqual(len(catalog), 3)
            self.assertFalse(list(output.rglob("*.html")))
            for product in PRODUCTS:
                folder = output / product["slug"]
                for name in ("cover.svg", "preview.svg", "README.md", "product-promo.md"):
                    self.assertTrue((folder / name).is_file(), f"Missing {name}")
            video = output / "ai-video-studio" / "video-preview.mp4"
            if shutil.which("ffmpeg"):
                self.assertTrue(video.is_file())
                self.assertGreater(video.stat().st_size, 1000)
            with zipfile.ZipFile(bundle) as archive:
                self.assertIsNone(archive.testzip())
                self.assertIn("OPEN-ME.md", archive.namelist())
                self.assertIn("ai-video-studio/video-script.md", archive.namelist())

    def test_unique_slugs(self):
        slugs = [p["slug"] for p in PRODUCTS]
        self.assertEqual(len(slugs), len(set(slugs)))

if __name__ == "__main__":
    unittest.main()
