from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def read_config(name):
    return yaml.safe_load((ROOT / "config" / name).read_text(encoding="utf-8"))


def test_all_eight_workers_are_defined():
    workers = read_config("agents.yaml")["workers"]
    assert len(workers) == 8
    assert all(worker.get("enabled") for worker in workers.values())


def test_fashion_pipeline_targets_both_platforms():
    config = read_config("pipeline.yaml")["production"]
    assert config["daily_video_target_min"] == 5
    assert config["daily_video_target_max"] == 10
    assert set(config["platforms"]) == {"tiktok", "shopee"}
    assert config["video"]["width"] == 1080
    assert config["video"]["height"] == 1920


def test_publishing_requires_quality_and_authorization():
    publishing = read_config("pipeline.yaml")["production"]["publishing"]
    assert publishing["require_qa_pass"] is True
    assert publishing["require_authorized_account"] is True
    assert publishing["prevent_duplicate_posts"] is True
