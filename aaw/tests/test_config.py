import yaml

ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]


def read_config(name):
    return yaml.safe_load((ROOT / "config" / name).read_text(encoding="utf-8"))


def test_all_eight_workers_are_defined():
    workers = read_config("agents.yaml")["workers"]
    assert len(workers) == 8
    assert all(worker.get("enabled") for worker in workers.values())


def test_fashion_pipeline_targets_five_videos_and_both_platforms():
    config = read_config("pipeline.yaml")["production"]
    assert config["daily_video_target_min"] == 5
    assert config["daily_video_target_max"] == 5
    assert set(config["platforms"]) == {"tiktok", "shopee"}
    assert config["video"]["width"] == 1080
    assert config["video"]["height"] == 1920


def test_free_only_budget_and_no_paid_fallback():
    budget = read_config("pipeline.yaml")["production"]["ai_budget"]
    assert budget["mode"] == "free_only"
    assert budget["daily_token_limit"] == 60000
    assert budget["paid_api_fallback"] is False
    assert all(p["tier"] == "free" for p in budget["providers"] if p["enabled"])


def test_publishing_requires_quality_and_authorization():
    publishing = read_config("pipeline.yaml")["production"]["publishing"]
    assert publishing["require_qa_pass"] is True
    assert publishing["require_authorized_account"] is True
    assert publishing["prevent_duplicate_posts"] is True
