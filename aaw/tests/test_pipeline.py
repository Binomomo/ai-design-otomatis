from pathlib import Path

from aaw import pipeline


def test_produce_video_runs_local_steps_and_requires_audio_qa(tmp_path, monkeypatch):
    calls = []
    manifest = {"scenes": [{"image": "x.jpg"}], "_total_duration": 20}
    monkeypatch.setattr(pipeline, "load_manifest", lambda path: manifest)
    monkeypatch.setattr(pipeline, "load_script", lambda path: "Narasi produk.")
    def voice(text, output, **kwargs):
        calls.append(("voice", text, Path(output).suffix))
        Path(output).write_bytes(b"wav")
        return Path(output)
    def render(data, output):
        calls.append(("render", data.get("_resolved_audio")))
        Path(output).write_bytes(b"mp4")
        return Path(output)
    def qa(path, require_audio=False):
        calls.append(("qa", require_audio))
        return {"status": "passed", "audio_present": True}
    monkeypatch.setattr(pipeline, "generate_voiceover", voice)
    monkeypatch.setattr(pipeline, "render_video", render)
    monkeypatch.setattr(pipeline, "run_qa", qa)
    result = pipeline.produce_video(tmp_path / "content.json", tmp_path / "manifest.json",
                                    tmp_path / "final.mp4")
    assert result["status"] == "completed"
    assert result["ai_tokens_used"] == 0
    assert calls[0][0] == "voice"
    assert calls[1][0] == "render"
    assert calls[2] == ("qa", True)


def test_produce_video_reports_qa_failure(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "load_manifest", lambda path: {"scenes": []})
    monkeypatch.setattr(pipeline, "load_script", lambda path: "Narasi.")
    monkeypatch.setattr(pipeline, "generate_voiceover", lambda *a, **k: None)
    monkeypatch.setattr(pipeline, "render_video", lambda *a, **k: Path(tmp_path / "final.mp4"))
    monkeypatch.setattr(pipeline, "run_qa", lambda *a, **k: {"status": "failed", "errors": ["no audio"]})
    result = pipeline.produce_video(tmp_path / "content.json", tmp_path / "manifest.json",
                                    tmp_path / "final.mp4")
    assert result["status"] == "qa_failed"
