"""Local FFmpeg renderer for user-owned product assets and licensed audio."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


def load_manifest(path: str | Path) -> dict[str, Any]:
    manifest_path = Path(path).resolve()
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Render manifest must be a JSON object.")
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Manifest requires a non-empty scenes list.")
    total = 0
    for index, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            raise ValueError(f"Scene {index} must be an object.")
        image = scene.get("image")
        seconds = scene.get("duration_seconds")
        overlay = scene.get("text", "")
        if not isinstance(image, str) or not image.strip():
            raise ValueError(f"Scene {index} requires an image path.")
        if not isinstance(seconds, (int, float)) or isinstance(seconds, bool) or seconds <= 0:
            raise ValueError(f"Scene {index} duration_seconds must be positive.")
        if not isinstance(overlay, str):
            raise ValueError(f"Scene {index} text must be a string.")
        asset = (manifest_path.parent / image).resolve()
        if not asset.is_file():
            raise ValueError(f"Scene {index} image does not exist: {asset}")
        scene["_resolved_image"] = str(asset)
        total += seconds
    if not 15 <= total <= 30:
        raise ValueError("Total scene duration must be between 15 and 30 seconds.")
    audio = data.get("audio")
    if audio:
        if not isinstance(audio, str):
            raise ValueError("audio must be a path string.")
        audio_path = (manifest_path.parent / audio).resolve()
        if not audio_path.is_file():
            raise ValueError(f"Audio file does not exist: {audio_path}")
        data["_resolved_audio"] = str(audio_path)
    data["_total_duration"] = total
    return data


def render_video(manifest: dict[str, Any], output: str | Path,
                 ffmpeg_bin: str = "ffmpeg") -> Path:
    executable = shutil.which(ffmpeg_bin)
    if not executable:
        raise RuntimeError("FFmpeg was not found. Install FFmpeg locally and retry.")
    output_path = Path(output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = output_path.parent / (output_path.stem + "_render_tmp")
    temp_dir.mkdir(exist_ok=True)
    concat_file = temp_dir / "concat.txt"
    segment_paths: list[Path] = []
    try:
        for index, scene in enumerate(manifest["scenes"]):
            segment = temp_dir / f"scene_{index:02d}.mp4"
            text_file = temp_dir / f"scene_{index:02d}.txt"
            overlay = scene.get("text", "")
            text_file.write_text(overlay, encoding="utf-8")
            video_filter = ("scale=1080:1920:force_original_aspect_ratio=increase,"
                            "crop=1080:1920,setsar=1,fps=30,format=yuv420p")
            if overlay.strip():
                video_filter += (f",drawtext=textfile='{text_file.as_posix()}':"
                                 "fontcolor=white:fontsize=54:box=1:boxcolor=black@0.55:"
                                 "boxborderw=24:x=(w-text_w)/2:y=h*0.78")
            command = [
                executable, "-y", "-loop", "1", "-i", scene["_resolved_image"],
                "-t", str(scene["duration_seconds"]), "-vf", video_filter,
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                str(segment),
            ]
            subprocess.run(command, check=True, capture_output=True, text=True)
            segment_paths.append(segment)
        concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in segment_paths),
                               encoding="utf-8")
        joined = temp_dir / "joined.mp4"
        subprocess.run([executable, "-y", "-f", "concat", "-safe", "0", "-i",
                        str(concat_file), "-c", "copy", str(joined)],
                       check=True, capture_output=True, text=True)
        command = [executable, "-y", "-i", str(joined)]
        if manifest.get("_resolved_audio"):
            command += ["-i", manifest["_resolved_audio"], "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-c:a", "aac", "-shortest"]
        else:
            command += ["-map", "0:v:0", "-c:v", "copy", "-an"]
        command += ["-movflags", "+faststart", str(output_path)]
        subprocess.run(command, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or "FFmpeg failed")[-1200:]
        raise RuntimeError(f"FFmpeg render failed: {detail}") from None
    finally:
        for item in temp_dir.glob("*"):
            item.unlink(missing_ok=True)
        temp_dir.rmdir()
    return output_path
