from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml

from aaw.content import generate_content, load_product
from aaw.cinematic import render_cinematic_from_file
from aaw.render import load_manifest, render_video
from aaw.qa import run_qa
from aaw.pipeline import produce_video
from aaw.usage import TokenLedger
from aaw.voiceover import generate_voiceover, load_script

ROOT = Path(__file__).resolve().parents[2]


def load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as stream:
        data = yaml.safe_load(stream)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a YAML mapping")
    return data


def validate() -> None:
    agents = load_yaml(ROOT / "config" / "agents.yaml")
    pipeline = load_yaml(ROOT / "config" / "pipeline.yaml")
    workers = agents.get("workers", {})
    expected = {"research_agent", "product_analyst", "copywriter_agent", "visual_agent",
                "video_agent", "qa_agent", "publisher_agent", "analytics_agent"}
    missing = expected - set(workers)
    if missing:
        raise ValueError(f"Missing worker definitions: {', '.join(sorted(missing))}")
    production = pipeline.get("production", {})
    if production.get("daily_video_target_min", 0) != 5 or production.get("daily_video_target_max", 0) != 5:
        raise ValueError("This deployment is configured for exactly 5 videos/day")
    video = production.get("video", {})
    if video.get("width") != 1080 or video.get("height") != 1920:
        raise ValueError("Expected vertical 1080x1920 output")
    if not {"tiktok", "shopee"}.issubset(set(production.get("platforms", []))):
        raise ValueError("Both TikTok and Shopee must be configured")
    budget = production.get("ai_budget", {})
    if budget.get("mode") != "free_only" or budget.get("daily_token_limit") != 60000:
        raise ValueError("Expected free-only mode with a 60,000 token daily limit")
    if budget.get("paid_api_fallback") is not False:
        raise ValueError("Paid API fallback must remain disabled")
    if any(p.get("tier") != "free" for p in budget.get("providers", []) if p.get("enabled")):
        raise ValueError("Enabled providers must be explicitly marked free")
    print(f"AAW config valid: {len(expected)} workers; niche={agents.get('niche')}; "
          "daily_target=5; token_limit=60000; mode=free_only")


def main() -> None:
    parser = argparse.ArgumentParser(description="AAW affiliate content factory")
    parser.add_argument("command", choices=["validate", "usage", "content", "render", "cinematic", "qa", "voiceover", "produce"])
    parser.add_argument("--input", help="Input JSON path")
    parser.add_argument("--manifest", help="Render manifest JSON for produce command")
    parser.add_argument("--provider", choices=["gemini", "groq", "openrouter"], default="gemini")
    parser.add_argument("--output", help="Output JSON or MP4 path")
    parser.add_argument("--require-audio", action="store_true", help="Fail QA if audio is missing")
    parser.add_argument("--smoke-test", action="store_true",
                        help="Use lightweight CI-only render and QA profile")
    parser.add_argument("--voice", default="id", help="eSpeak voice identifier (default: id)")
    parser.add_argument("--speed", type=int, default=165, help="Voice speed in words per minute")
    parser.add_argument("--pitch", type=int, default=50, help="Voice pitch from 0 to 99")
    args = parser.parse_args()
    if args.command == "validate":
        validate()
    elif args.command == "usage":
        config = load_yaml(ROOT / "config" / "pipeline.yaml")["production"]["ai_budget"]
        ledger = TokenLedger(ROOT / config["usage_database"],
                             config["daily_token_limit"], config["timezone"])
        print(json.dumps(ledger.report(), indent=2))
    elif args.command == "render":
        if not args.input or not args.output:
            parser.error("render requires --input render-manifest.json and --output video.mp4")
        manifest = load_manifest(args.input)
        output = render_video(manifest, args.output)
        print(json.dumps({"status": "rendered", "video": str(output),
                          "duration_seconds": manifest["_total_duration"],
                          "resolution": "1080x1920",
                          "audio_included": bool(manifest.get("_resolved_audio"))}, indent=2))
    elif args.command == "cinematic":
        if not args.input or not args.output:
            parser.error("cinematic requires --input render-manifest.json and --output video.mp4")
        output, duration = render_cinematic_from_file(
            args.input, args.output, smoke_test=args.smoke_test)
        print(json.dumps({"status": "rendered", "video": str(output),
                          "duration_seconds": duration, "resolution": "1080x1920",
                          "renderer": "cinematic"}, indent=2))
    elif args.command == "qa":
        if not args.input:
            parser.error("qa requires --input video.mp4")
        report = run_qa(args.input, require_audio=args.require_audio,
                        smoke_test=args.smoke_test)
        print(json.dumps(report, indent=2))
        if report["status"] != "passed":
            raise SystemExit(1)
    elif args.command == "voiceover":
        if not args.input or not args.output:
            parser.error("voiceover requires --input script.txt or content.json and --output voice.wav")
        script = load_script(args.input)
        output = generate_voiceover(script, args.output, voice=args.voice,
                                    speed=args.speed, pitch=args.pitch)
        print(json.dumps({"status": "generated", "audio": str(output),
                          "format": "wav", "engine": "local-espeak"}, indent=2))
    elif args.command == "produce":
        if not args.input or not args.manifest or not args.output:
            parser.error("produce requires --input content.json --manifest render-manifest.json --output video.mp4")
        result = produce_video(args.input, args.manifest, args.output,
                               voice=args.voice, speed=args.speed, pitch=args.pitch)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if result["status"] != "completed":
            raise SystemExit(1)
    elif args.command == "content":
        if not args.input:
            parser.error("content requires --input")
        config = load_yaml(ROOT / "config" / "pipeline.yaml")["production"]["ai_budget"]
        product = load_product(args.input)
        ledger = TokenLedger(ROOT / config["usage_database"],
                             config["daily_token_limit"], config["timezone"])
        result, usage = generate_content(product, args.provider, ledger)
        payload = {"content": result, "usage": usage, "status": "qa_pending"}
        rendered = json.dumps(payload, ensure_ascii=False, indent=2)
        if args.output:
            Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        else:
            print(rendered)


if __name__ == "__main__":
    main()
