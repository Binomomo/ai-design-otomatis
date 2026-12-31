"""Technical validation for rendered videos using local FFprobe."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


def inspect_video(path: str | Path, ffprobe_bin: str = "ffprobe") -> dict[str, Any]:
    video = Path(path).resolve()
    if not video.is_file():
        raise ValueError(f"Video file does not exist: {video}")
    executable = shutil.which(ffprobe_bin)
    if not executable:
        raise RuntimeError("FFprobe was not found. Install FFmpeg/FFprobe and retry.")
    command = [executable, "-v", "error", "-show_streams", "-show_format",
               "-of", "json", str(video)]
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True)
        return json.loads(result.stdout)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"FFprobe failed: {(exc.stderr or '')[-1200:]}") from None
    except json.JSONDecodeError:
        raise ValueError("FFprobe returned invalid JSON.") from None


def validate_probe(data: dict[str, Any], require_audio: bool = False,
                   smoke_test: bool = False) -> dict[str, Any]:
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    errors: list[str] = []
    if video is None:
        errors.append("missing video stream")
    fmt = data.get("format", {})
    try:
        duration = float(fmt.get("duration", video.get("duration") if video else 0))
    except (TypeError, ValueError):
        duration = 0.0
    if not 15 <= duration <= 30:
        errors.append("duration must be between 15 and 30 seconds")
    if video:
        if video.get("codec_name") != "h264":
            errors.append("video codec must be H.264")
        expected_size = (180, 320) if smoke_test else (1080, 1920)
        if (video.get("width"), video.get("height")) != expected_size:
            errors.append(f"resolution must be {expected_size[0]}x{expected_size[1]}")
        rate = video.get("avg_frame_rate", "0/1")
        try:
            numerator, denominator = rate.split("/", 1)
            fps = float(numerator) / float(denominator)
        except (ValueError, ZeroDivisionError, AttributeError):
            fps = 0.0
        expected_fps = 1.0 if smoke_test else 30.0
        if abs(fps - expected_fps) > 0.05:
            errors.append(f"frame rate must be {expected_fps:g} fps")
    if require_audio and audio is None:
        errors.append("audio stream is required but missing")
    return {
        "status": "failed" if errors else "passed",
        "duration_seconds": round(duration, 3),
        "resolution": f"{video.get('width')}x{video.get('height')}" if video else None,
        "video_codec": video.get("codec_name") if video else None,
        "frame_rate": round(fps, 3) if video else None,
        "audio_present": audio is not None,
        "errors": errors,
        "human_review_required": True,
    }


def run_qa(path: str | Path, require_audio: bool = False,
           ffprobe_bin: str = "ffprobe",
           smoke_test: bool = False) -> dict[str, Any]:
    report = validate_probe(inspect_video(path, ffprobe_bin), require_audio,
                            smoke_test=smoke_test)
    report["video"] = str(Path(path).resolve())
    return report
