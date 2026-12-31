"""Motion-led vertical product video renderer using local FFmpeg only."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any

from aaw.render import load_manifest


def render_cinematic(manifest: dict[str, Any], output: str | Path,
                     ffmpeg_bin: str = "ffmpeg",
                     smoke_test: bool = False) -> Path:
    """Render still product photos with slow camera motion and clean text cards.

    Assets must be user-owned or licensed. No network or paid API is used.
    """
    ffmpeg = shutil.which(ffmpeg_bin)
    if not ffmpeg:
        raise RuntimeError("FFmpeg was not found. Install FFmpeg and retry.")

    output_path = Path(output).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    work = output_path.parent / (output_path.stem + "_cinematic_tmp")
    work.mkdir(exist_ok=True)
    segments: list[Path] = []
    concat_file = work / "concat.txt"

    try:
        for index, scene in enumerate(manifest["scenes"]):
            seconds = float(scene["duration_seconds"])
            segment = work / f"scene_{index:02d}.mp4"
            text_file = work / f"scene_{index:02d}.txt"
            overlay = str(scene.get("text", "")).strip()
            text_file.write_text(overlay, encoding="utf-8")

            width, height, fps = (180, 320, 1) if smoke_test else (1080, 1920, 30)
            filters = [
                f"scale={width}:{height}:force_original_aspect_ratio=increase",
                f"crop={width}:{height}",
                f"fps={fps}",
                "setsar=1",
                "fade=t=in:st=0:d=0.25",
                f"fade=t=out:st={max(0.0, seconds - 0.25):.3f}:d=0.25",
                "format=yuv420p",
            ]
            if overlay:
                filters.append(
                    f"drawtext=textfile='{text_file.as_posix()}':"
                    "fontcolor=white:fontsize=40:line_spacing=10:"
                    "box=1:boxcolor=black@0.58:boxborderw=22:"
                    "x=(w-text_w)/2:y=h*0.77"
                )

            command = [
                ffmpeg, "-y", "-loop", "1", "-framerate", str(fps), "-i", scene["_resolved_image"],
                "-t", str(seconds), "-vf", ",".join(filters),
                "-an", "-c:v", "libx264", "-preset", "ultrafast",
                "-threads", "2", "-crf", "30" if smoke_test else "23",
                "-pix_fmt", "yuv420p", str(segment),
            ]
            subprocess.run(command, check=True, capture_output=True, text=True, timeout=180)
            segments.append(segment)

        concat_file.write_text(
            "".join(f"file '{path.as_posix()}'\\n" for path in segments),
            encoding="utf-8",
        )
        joined = work / "joined.mp4"
        subprocess.run(
            [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i",
             str(concat_file), "-c", "copy", str(joined)],
            check=True, capture_output=True, text=True, timeout=60,
        )

        command = [ffmpeg, "-y", "-i", str(joined)]
        if manifest.get("_resolved_audio"):
            command += [
                "-i", manifest["_resolved_audio"], "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
            ]
        else:
            command += ["-map", "0:v:0", "-c:v", "copy", "-an"]
        command += ["-movflags", "+faststart", str(output_path)]
        subprocess.run(command, check=True, capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"Cinematic render exceeded its {exc.timeout}-second safety limit."
        ) from None
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or "FFmpeg failed")[-1600:]
        raise RuntimeError(f"Cinematic render failed: {detail}") from None
    finally:
        for item in work.glob("*"):
            item.unlink(missing_ok=True)
        work.rmdir()

    return output_path


def render_cinematic_from_file(manifest_path: str | Path,
                               output: str | Path,
                               smoke_test: bool = False) -> tuple[Path, int]:
    manifest = load_manifest(manifest_path)
    rendered = render_cinematic(manifest, output, smoke_test=smoke_test)
    return rendered, int(manifest["_total_duration"])
