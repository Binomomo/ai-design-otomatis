"""Local, free text-to-speech using eSpeak NG; no network or API calls."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path


def load_script(path: str | Path) -> str:
    source = Path(path)
    raw = source.read_text(encoding="utf-8")
    if source.suffix.lower() == ".json":
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            raise ValueError("Voice-over JSON input is invalid.") from None
        if not isinstance(data, dict):
            raise ValueError("Voice-over JSON input must be an object.")
        if isinstance(data.get("content"), dict):
            data = data["content"]
        script = data.get("voiceover")
    else:
        script = raw
    if not isinstance(script, str) or not script.strip():
        raise ValueError("Voice-over script must contain non-empty text.")
    return script.strip()


def generate_voiceover(
    text: str,
    output: str | Path,
    voice: str = "id",
    speed: int = 165,
    pitch: int = 50,
    executable: str | None = None,
) -> Path:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Voice-over text must not be empty.")
    if not isinstance(voice, str) or not voice.strip():
        raise ValueError("Voice must be a non-empty eSpeak voice identifier.")
    if not isinstance(speed, int) or isinstance(speed, bool) or not 80 <= speed <= 450:
        raise ValueError("Speed must be an integer from 80 to 450 words per minute.")
    if not isinstance(pitch, int) or isinstance(pitch, bool) or not 0 <= pitch <= 99:
        raise ValueError("Pitch must be an integer from 0 to 99.")
    binary = executable or shutil.which("espeak-ng") or shutil.which("espeak")
    if not binary:
        raise RuntimeError(
            "eSpeak NG was not found. Install eSpeak NG locally; no cloud TTS fallback is used."
        )
    output_path = Path(output).resolve()
    if output_path.suffix.lower() != ".wav":
        raise ValueError("Voice-over output must use the .wav extension.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = [binary, "-v", voice, "-s", str(speed), "-p", str(pitch),
               "-w", str(output_path), "--stdin"]
    try:
        subprocess.run(command, input=text, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or "eSpeak NG failed")[-1000:]
        raise RuntimeError(f"Local voice-over generation failed: {detail}") from None
    if not output_path.is_file() or output_path.stat().st_size == 0:
        raise RuntimeError("eSpeak NG did not create a non-empty WAV file.")
    return output_path
