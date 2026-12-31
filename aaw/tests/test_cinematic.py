from pathlib import Path

from aaw import cinematic


def test_cinematic_renderer_uses_motion_and_builds_concat(tmp_path, monkeypatch):
    image = tmp_path / "product.jpg"
    image.write_bytes(b"asset")
    manifest = {
        "scenes": [{
            "_resolved_image": str(image),
            "duration_seconds": 15,
            "text": "KAOS CELCIUS",
        }]
    }
    commands = []

    monkeypatch.setattr(cinematic.shutil, "which", lambda name: "/usr/bin/ffmpeg")

    def fake_run(command, **kwargs):
        commands.append(command)
        # Create output artifacts expected by the next step.
        Path(command[-1]).write_bytes(b"video")
        return None

    monkeypatch.setattr(cinematic.subprocess, "run", fake_run)
    output = tmp_path / "final.mp4"
    result = cinematic.render_cinematic(manifest, output)

    assert result == output.resolve()
    assert len(commands) == 3
    assert any("scale=1080:1920" in str(arg) for arg in commands[0])
    assert any("fps=30" in str(arg) for arg in commands[0])
    assert any("fade=t=in" in str(arg) for arg in commands[0])
    concat = tmp_path / "final_cinematic_tmp" / "concat.txt"
    # Temporary directory is removed after successful rendering.
    assert not concat.exists()
    assert output.exists()


def test_cinematic_renderer_requires_ffmpeg(tmp_path, monkeypatch):
    monkeypatch.setattr(cinematic.shutil, "which", lambda name: None)
    try:
        cinematic.render_cinematic({"scenes": []}, tmp_path / "out.mp4")
    except RuntimeError as exc:
        assert "FFmpeg was not found" in str(exc)
    else:
        raise AssertionError("Expected FFmpeg requirement error")
