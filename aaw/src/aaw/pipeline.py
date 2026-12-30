"""Local end-to-end narration, render, and technical QA orchestration."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from aaw.qa import run_qa
from aaw.render import load_manifest, render_video
from aaw.voiceover import generate_voiceover, load_script


def produce_video(
    content_path: str | Path,
    manifest_path: str | Path,
    output_path: str | Path,
    voice: str = "id",
    speed: int = 165,
    pitch: int = 50,
) -> dict[str, Any]:
    """Create local WAV narration, render MP4, then require technical audio QA.

    The manifest must map every storyboard scene to a user-owned/licensed image.
    No AI provider or network call is made by this function.
    """
    content_file = Path(content_path).resolve()
    manifest = load_manifest(manifest_path)
    script = load_script(content_file)
    audio_path = Path(output_path).resolve().with_suffix(".voiceover.wav")
    generate_voiceover(script, audio_path, voice=voice, speed=speed, pitch=pitch)
    manifest["_resolved_audio"] = str(audio_path)
    video_path = render_video(manifest, output_path)
    qa_report = run_qa(video_path, require_audio=True)
    return {
        "status": "completed" if qa_report["status"] == "passed" else "qa_failed",
        "video": str(video_path),
        "audio": str(audio_path),
        "qa": qa_report,
        "human_review_required": True,
        "ai_tokens_used": 0,
    }
