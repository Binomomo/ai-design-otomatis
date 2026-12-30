import json
from pathlib import Path

import pytest

from aaw.render import load_manifest


def test_manifest_requires_15_to_30_seconds(tmp_path):
    image = tmp_path / "product.jpg"
    image.write_bytes(b"not-an-image-but-present")
    manifest = {"scenes": [{"image": "product.jpg", "duration_seconds": 10}]}
    path = tmp_path / "render.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="15 and 30"):
        load_manifest(path)


def test_manifest_resolves_assets_and_audio(tmp_path):
    (tmp_path / "product.jpg").write_bytes(b"asset")
    (tmp_path / "voice.mp3").write_bytes(b"audio")
    path = tmp_path / "render.json"
    path.write_text(json.dumps({
        "scenes": [{"image": "product.jpg", "duration_seconds": 15, "text": "Produk"}],
        "audio": "voice.mp3"
    }), encoding="utf-8")
    result = load_manifest(path)
    assert result["scenes"][0]["_resolved_image"] == str((tmp_path / "product.jpg").resolve())
    assert result["_resolved_audio"] == str((tmp_path / "voice.mp3").resolve())
    assert result["_total_duration"] == 15


def test_manifest_rejects_missing_asset(tmp_path):
    path = tmp_path / "render.json"
    path.write_text(json.dumps({
        "scenes": [{"image": "missing.jpg", "duration_seconds": 15}]
    }), encoding="utf-8")
    with pytest.raises(ValueError, match="does not exist"):
        load_manifest(path)
