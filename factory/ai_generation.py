from __future__ import annotations
import base64, json, os, time, urllib.error, urllib.request
from pathlib import Path

OPENAI_URL = "https://api.openai.com/v1/images/generations"
RUNWAY_URL = "https://api.dev.runwayml.com/v1"

def post_json(url, payload, headers):
    request = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"API HTTP {exc.code}: {exc.read().decode(errors='replace')[:1200]}") from exc

def generate_image(key, prompt, path):
    model = os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-2.5-sunburst")
    data = post_json(OPENAI_URL, {"model":model,"prompt":prompt,"size":"1536x1024","quality":"high","output_format":"png","n":1},
                     {"Authorization":f"Bearer {key}","Content-Type":"application/json"})
    images = data.get("data") or []
    if not images or not images[0].get("b64_json"):
        raise RuntimeError("OpenAI returned no image data.")
    path.write_bytes(base64.b64decode(images[0]["b64_json"]))

def generate_video(key, prompt, path):
    headers = {"Authorization":f"Bearer {key}","X-Runway-Version":"2024-11-06","Content-Type":"application/json"}
    model = os.getenv("RUNWAY_VIDEO_MODEL", "seedance2_5")
    task = post_json(f"{RUNWAY_URL}/text_to_video", {"model":model,"promptText":prompt,"ratio":"720:1280","duration":5}, headers)
    task_id = task.get("id")
    if not task_id: raise RuntimeError(f"Runway returned no task id: {task}")
    for _ in range(90):
        req = urllib.request.Request(f"{RUNWAY_URL}/tasks/{task_id}", headers={"Authorization":f"Bearer {key}","X-Runway-Version":"2024-11-06"})
        try:
            with urllib.request.urlopen(req, timeout=45) as response: state = json.loads(response.read().decode())
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"Runway polling HTTP {exc.code}: {exc.read().decode(errors='replace')[:1200]}") from exc
        status = state.get("status")
        if status == "SUCCEEDED":
            outputs = state.get("output") or []
            if not outputs: raise RuntimeError(f"Runway succeeded without output: {state}")
            with urllib.request.urlopen(outputs[0], timeout=180) as response: path.write_bytes(response.read())
            if path.stat().st_size < 10000: raise RuntimeError("Runway video download is unexpectedly small.")
            return
        if status in {"FAILED","CANCELLED"}: raise RuntimeError(f"Runway generation {status}: {state}")
        time.sleep(5)
    raise TimeoutError(f"Runway task {task_id} exceeded the polling window.")

def generate_ai_assets(output: Path):
    result = {"openai_images":0,"runway_videos":0,"skipped":[]}
    openai_key = os.getenv("OPENAI_API_KEY","").strip()
    runway_key = os.getenv("RUNWAYML_API_SECRET","").strip()
    if openai_key:
        jobs = [
          (output/"ai-design-studio"/"ai-generated-brand-artwork.png",
           "Premium original brand identity art direction board for NORTH / STUDIO. Editorial Swiss design meets warm modern minimalism, deep forest green, muted sage, parchment and copper palette, sophisticated typographic hierarchy, precise geometric symbol, tactile paper and subtle grain, impeccable spacing, no devices, no watermark. Landscape 3:2."),
          (output/"design-template-pack"/"ai-generated-social-campaign.png",
           "Premium social media campaign artwork for a fictional contemporary lifestyle brand. Warm ivory background, forest green and terracotta palette, striking sculptural abstract still-life, generous negative space for later typography, refined editorial composition, subtle paper texture, crisp detail, no readable text, no logos, no watermark. Landscape 3:2.")
        ]
        for path,prompt in jobs:
            generate_image(openai_key,prompt,path)
            result["openai_images"] += 1
    else: result["skipped"].append("OPENAI_API_KEY missing: real AI images skipped.")
    if runway_key:
        generate_video(runway_key,
          "Premium cinematic vertical 9:16 product campaign film for a contemporary design studio. A sculptural matte ivory object and flowing terracotta fabric in a deep forest-green studio, dramatic softbox lighting, slow elegant camera orbit, subtle floating dust, rich tactile materials, sophisticated art direction, smooth natural motion, no text, logos or watermark. Five seconds.",
          output/"ai-video-studio"/"ai-generated-video.mp4")
        result["runway_videos"] += 1
    else: result["skipped"].append("RUNWAYML_API_SECRET missing: real AI video skipped.")
    status = ["# Real AI generation status","",f"- OpenAI images generated: {result['openai_images']}",f"- Runway videos generated: {result['runway_videos']}","","## Skipped providers",*([f"- {x}" for x in result["skipped"]] or ["- None"]),"","Only actual provider outputs use the ai-generated filename prefix. Missing keys never produce fake AI output."]
    (output/"AI-GENERATION-STATUS.md").write_text("\n".join(status)+"\n",encoding="utf-8")
    return result
