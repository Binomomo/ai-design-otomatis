from aaw.qa import validate_probe


def good_probe():
    return {
        "format": {"duration": "20.0"},
        "streams": [
            {"codec_type": "video", "codec_name": "h264", "width": 1080,
             "height": 1920, "avg_frame_rate": "30/1"},
            {"codec_type": "audio", "codec_name": "aac"},
        ],
    }


def test_valid_video_passes_and_requires_human_review():
    result = validate_probe(good_probe(), require_audio=True)
    assert result["status"] == "passed"
    assert result["audio_present"] is True
    assert result["human_review_required"] is True
    assert result["errors"] == []


def test_invalid_video_reports_all_technical_errors():
    data = {"format": {"duration": "31"}, "streams": [
        {"codec_type": "video", "codec_name": "mpeg4", "width": 720,
         "height": 1280, "avg_frame_rate": "25/1"}
    ]}
    result = validate_probe(data, require_audio=True)
    assert result["status"] == "failed"
    assert len(result["errors"]) == 5


def test_missing_video_stream_fails():
    result = validate_probe({"format": {"duration": "20"}, "streams": []})
    assert result["status"] == "failed"
    assert "missing video stream" in result["errors"]
