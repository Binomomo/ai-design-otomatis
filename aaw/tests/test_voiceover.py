import json
from pathlib import Path

import pytest

from aaw.voiceover import generate_voiceover, load_script


def test_load_plain_text_script(tmp_path):
    source = tmp_path / "script.txt"
    source.write_text("Halo, ini produk pilihan.", encoding="utf-8")
    assert load_script(source) == "Halo, ini produk pilihan."


def test_load_content_factory_json(tmp_path):
    source = tmp_path / "content.json"
    source.write_text(json.dumps({"content": {"voiceover": "Narasi produk."}}), encoding="utf-8")
    assert load_script(source) == "Narasi produk."


def test_reject_empty_script(tmp_path):
    source = tmp_path / "empty.txt"
    source.write_text("  ", encoding="utf-8")
    with pytest.raises(ValueError, match="non-empty"):
        load_script(source)


def test_reject_invalid_speed(tmp_path):
    with pytest.raises(ValueError, match="Speed"):
        generate_voiceover("Halo", tmp_path / "voice.wav", speed=20, executable="espeak-ng")


def test_reject_non_wav_output(tmp_path):
    with pytest.raises(ValueError, match=".wav"):
        generate_voiceover("Halo", tmp_path / "voice.mp3", executable="espeak-ng")


def test_missing_engine_fails_without_cloud_fallback(tmp_path, monkeypatch):
    monkeypatch.setattr("aaw.voiceover.shutil.which", lambda _: None)
    with pytest.raises(RuntimeError, match="no cloud TTS fallback"):
        generate_voiceover("Halo", tmp_path / "voice.wav")
