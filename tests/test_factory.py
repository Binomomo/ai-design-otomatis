import json,shutil,tempfile,unittest,zipfile
from pathlib import Path
from factory.build import PRODUCTS,build
class FactoryTests(unittest.TestCase):
 def test_three_families(self):
  self.assertEqual({p["slug"] for p in PRODUCTS},{"ai-video-studio","ai-design-studio","design-template-pack"})
 def test_viewable_pngs_and_bundle(self):
  with tempfile.TemporaryDirectory() as t:
   out=Path(t)/"dist"; bundle=build(out)
   self.assertTrue(bundle.is_file()); self.assertFalse(list(out.rglob("*.html")))
   for p in PRODUCTS:
    folder=out/p["slug"]
    for n in ("cover.svg","cover.png","preview.svg","preview.png","README.md","product-promo.md"):
     self.assertTrue((folder/n).is_file(),f"missing {n}")
    self.assertGreater((folder/"cover.png").stat().st_size,1000)
   video=out/"ai-video-studio"/"video-preview.mp4"
   if shutil.which("ffmpeg"): self.assertTrue(video.is_file())
   with zipfile.ZipFile(bundle) as z: self.assertIsNone(z.testzip())
 def test_unique_slugs(self):
  slugs=[p["slug"] for p in PRODUCTS]; self.assertEqual(len(slugs),len(set(slugs)))
if __name__=="__main__": unittest.main()
