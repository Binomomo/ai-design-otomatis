from __future__ import annotations
import csv, html, json, shutil, subprocess, zipfile
from pathlib import Path
from factory.focused_catalog import FOCUSED_PRODUCTS
from factory.packaging import create_preview_svg, create_promo_copy

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
PRODUCTS = FOCUSED_PRODUCTS

def write_csv(path: Path, rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        csv.writer(handle).writerows(rows)

def cover_svg(product: dict) -> str:
    title = html.escape(product["title"])
    category = html.escape(product["category"])
    accent = product["accent"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 760"><rect width="1200" height="760" rx="32" fill="{accent}"/><rect x="55" y="55" width="1090" height="650" rx="28" fill="#fff" opacity=".9"/><text x="110" y="150" font-family="Arial" font-size="24" letter-spacing="5" fill="#65716b">{category}</text><text x="110" y="285" font-family="Arial" font-size="62" font-weight="700" fill="#202b32">{title[:32]}</text><text x="110" y="360" font-family="Arial" font-size="29" fill="#64716f">Finished digital product pack</text><rect x="110" y="445" width="410" height="145" rx="18" fill="{accent}"/><rect x="565" y="445" width="520" height="145" rx="18" fill="#edf0ed"/><path d="M610 545l95-55 90 28 90-80 145 55" fill="none" stroke="#49645a" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>'''

def render_video_preview(folder: Path) -> bool:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False
    target = folder / "video-preview.mp4"
    vf = "drawbox=x='(w-500)/2+100*sin(t*1.1)':y=310:w=500:h=500:color=0x78958a@0.85:t=fill,drawtext=text='MAKE YOUR IDEA CLEAR':fontcolor=white:fontsize=42:x=(w-text_w)/2:y=570,drawtext=text='AI SHORT VIDEO CONCEPT':fontcolor=0xe9c9a7:fontsize=25:x=(w-text_w)/2:y=650"
    command = [ffmpeg, "-y", "-f", "lavfi", "-i", "color=c=0x20243a:s=720x1280:r=24:d=8", "-vf", vf, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target)]
    subprocess.run(command, check=True, capture_output=True)
    return target.is_file() and target.stat().st_size > 1000

def build(output: Path = DIST) -> Path:
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    (output / "OPEN-ME.md").write_text("# DIGITAL PRODUCT FILES\n\nOpen the product folders in your file manager. Each folder contains cover.svg and preview.svg, plus the final source files and sales copy. SVG can be viewed or edited in a local vector/image app such as Inkscape. No HTML catalog or Chrome browser is required.\n", encoding="utf-8")
    catalog = []
    for product in PRODUCTS:
        folder = output / product["slug"]
        folder.mkdir()
        (folder / "cover.svg").write_text(cover_svg(product), encoding="utf-8")
        (folder / "preview.svg").write_text(create_preview_svg(product), encoding="utf-8")
        (folder / "product-promo.md").write_text(create_promo_copy(product), encoding="utf-8")
        (folder / "README.md").write_text(f"# {product['title']}\n\n{product['description']}\n\nOpen cover.svg and preview.svg to inspect artwork. Edit SVG in a vector editor. Check commercial rights before publication.\n", encoding="utf-8")
        for filename, content in product["files"].items():
            path = folder / filename
            if filename.endswith(".csv"):
                write_csv(path, content)
            else:
                path.write_text(content, encoding="utf-8")
        if product["slug"] == "ai-video-studio":
            rendered = render_video_preview(folder)
            status = "MP4 motion preview included as video-preview.mp4." if rendered else "FFmpeg unavailable: MP4 preview not rendered. Install FFmpeg and rebuild."
            (folder / "VIDEO-STATUS.md").write_text(status + " This is a motion-design sample, not AI-generated footage.\n", encoding="utf-8")
        catalog.append({"slug": product["slug"], "title": product["title"], "category": product["category"], "files": sorted([*product["files"].keys(), "cover.svg", "preview.svg", "product-promo.md", "README.md"])})
    (output / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    bundle = output / "digital-products-bundle.zip"
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(output.rglob("*")):
            if file.is_file() and file != bundle:
                archive.write(file, file.relative_to(output))
    return bundle

if __name__ == "__main__":
    print(f"Created bundle: {build()}")
