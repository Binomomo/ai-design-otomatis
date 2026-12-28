from __future__ import annotations
import csv, html, json, shutil, subprocess, zipfile
from pathlib import Path
import cairosvg
from factory.focused_catalog import FOCUSED_PRODUCTS
from factory.packaging import create_preview_svg, create_promo_copy
from factory.ai_generation import generate_ai_assets
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/"dist"
PRODUCTS=FOCUSED_PRODUCTS

def cover_svg(p):
    title=html.escape(p["title"]); cat=html.escape(p["category"]); accent=p["accent"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000"><defs><linearGradient id="g" x2="1" y2="1"><stop stop-color="{accent}"/><stop offset="1" stop-color="#202b32"/></linearGradient></defs><rect width="1600" height="1000" fill="url(#g)"/><circle cx="1420" cy="120" r="300" fill="#fff" opacity=".08"/><rect x="85" y="75" width="1430" height="850" rx="48" fill="#fff"/><text x="155" y="205" font-family="Arial" font-size="28" font-weight="700" letter-spacing="7" fill="#75827c">{cat}</text><text x="155" y="365" font-family="Arial" font-size="76" font-weight="700" fill="#1f2d32">{title[:34]}</text><text x="155" y="440" font-family="Arial" font-size="30" fill="#62716c">A curated creative toolkit</text><rect x="155" y="545" width="370" height="230" rx="25" fill="{accent}"/><rect x="565" y="545" width="370" height="230" rx="25" fill="#e9eee9"/><rect x="975" y="545" width="370" height="230" rx="25" fill="#263b35"/><path d="M205 705l90-105 85 65 95-90" fill="none" stroke="#263b35" stroke-width="14" stroke-linecap="round"/><circle cx="750" cy="660" r="75" fill="#78958a"/><circle cx="750" cy="660" r="34" fill="#fff"/><path d="M1050 700l90-135 90 135z" fill="#d9b99e"/><text x="155" y="850" font-family="Arial" font-size="23" letter-spacing="3" fill="#75827c">EDITABLE ASSETS  •  VISUAL PREVIEWS  •  USAGE GUIDE</text></svg>'''

def render_svgs(folder):
    for source in folder.glob("*.svg"):
        cairosvg.svg2png(url=str(source),write_to=str(source.with_suffix(".png")),output_width=1600)

def render_video(folder):
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg: return False
    target=folder/"video-preview.mp4"
    graph=("[0:v]drawbox=x='-250+mod(t*95,950)':y=270:w=420:h=420:color=0x78958a@.95:t=fill,drawtext=text='THINK BIGGER':fontcolor=white:fontsize=54:x=(w-text_w)/2:y=760,drawtext=text='IDEA / 01':fontcolor=0xe9c9a7:fontsize=26:x=(w-text_w)/2:y=850[v0];"
    "[1:v]drawbox=x='150+120*sin(t*1.5)':y=350:w=420:h=420:color=0xe9c9a7@.95:t=fill,drawtext=text='DESIGN WITH PURPOSE':fontcolor=white:fontsize=43:x=(w-text_w)/2:y=760,drawtext=text='CREATE / 02':fontcolor=0xdce8e0:fontsize=26:x=(w-text_w)/2:y=850[v1];"
    "[2:v]drawbox=x='150+100*cos(t*1.2)':y=340:w=420:h=420:color=0x78958a@.95:t=fill,drawtext=text='MAKE IT MATTER':fontcolor=white:fontsize=52:x=(w-text_w)/2:y=760,drawtext=text='PUBLISH / 03':fontcolor=0xe9c9a7:fontsize=26:x=(w-text_w)/2:y=850[v2];[v0][v1][v2]concat=n=3:v=1:a=0,format=yuv420p[outv]")
    cmd=[ffmpeg,"-y","-f","lavfi","-i","color=c=0x20243a:s=720x1280:r=24:d=4","-f","lavfi","-i","color=c=0x263b35:s=720x1280:r=24:d=4","-f","lavfi","-i","color=c=0x293448:s=720x1280:r=24:d=4","-filter_complex",graph,"-map","[outv]","-an","-c:v","libx264","-preset","medium","-crf","19","-movflags","+faststart",str(target)]
    try: subprocess.run(cmd,check=True,capture_output=True,timeout=180)
    except (subprocess.CalledProcessError,subprocess.TimeoutExpired): return False
    return target.is_file() and target.stat().st_size>5000

def build(output=DIST):
    if output.exists(): shutil.rmtree(output)
    output.mkdir(parents=True)
    (output/"OPEN-ME.md").write_text("# YOUR DIGITAL PRODUCTS\n\nOpen PNG files in your image viewer. SVG files are editable originals. Open MP4 files in a video player. No browser or HTML catalog is needed.\n",encoding="utf-8")
    catalog=[]
    for p in PRODUCTS:
        folder=output/p["slug"]; folder.mkdir()
        (folder/"cover.svg").write_text(cover_svg(p),encoding="utf-8")
        (folder/"preview.svg").write_text(create_preview_svg(p),encoding="utf-8")
        (folder/"product-promo.md").write_text(create_promo_copy(p),encoding="utf-8")
        (folder/"README.md").write_text(f"# {p['title']}\n\n{p['description']}\n\nOpen cover.png and preview.png to view. PNG files are viewable immediately; SVG files are editable originals. Real AI provider outputs, when configured, are named ai-generated-*.\n",encoding="utf-8")
        for name,content in p["files"].items():
            path=folder/name
            if name.endswith(".csv"):
                with path.open("w",encoding="utf-8-sig",newline="") as f: csv.writer(f).writerows(content)
            else: path.write_text(content,encoding="utf-8")
        render_svgs(folder)
        if p["slug"]=="ai-video-studio":
            ok=render_video(folder)
            (folder/"VIDEO-STATUS.md").write_text(("12-second motion design MP4 included.\n" if ok else "MP4 rendering failed or FFmpeg unavailable.\n")+"This is a motion sample, not generated AI footage. Configure RUNWAYML_API_SECRET for real AI video.\n",encoding="utf-8")
        catalog.append({"slug":p["slug"],"title":p["title"],"category":p["category"]})
    generate_ai_assets(output)
    for item in catalog:
        item["files"]=sorted(x.name for x in (output/item["slug"]).iterdir())
    (output/"catalog.json").write_text(json.dumps(catalog,indent=2),encoding="utf-8")
    bundle=output/"digital-products-bundle.zip"
    with zipfile.ZipFile(bundle,"w",zipfile.ZIP_DEFLATED) as z:
        for f in sorted(output.rglob("*")):
            if f.is_file() and f!=bundle: z.write(f,f.relative_to(output))
    return bundle

if __name__=="__main__": print(f"Created bundle: {build()}")
