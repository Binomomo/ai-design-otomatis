import pytest

from aaw.content import validate_content


PRODUCT = {
    "product_name": "Tas selempang",
    "category": "tas",
    "verified_facts": ["Warna hitam", "Memiliki tali selempang yang dapat diatur"],
    "source_urls": ["https://example.com/product"],
    "affiliate_url": "https://example.com/affiliate",
}

CONTENT = {
    "hook": "Cari tas selempang simpel?",
    "duration_seconds": 20,
    "scenes": [
        {"duration_seconds": 10, "visual": "Tampilkan tas dari depan",
         "voiceover": "Tas berwarna hitam.", "on_screen_text": "Warna hitam",
         "fact_refs": ["Warna hitam"]},
        {"duration_seconds": 10, "visual": "Perlihatkan tali tas",
         "voiceover": "Talinya dapat diatur.", "on_screen_text": "Tali dapat diatur",
         "fact_refs": ["Memiliki tali selempang yang dapat diatur"]},
    ],
    "voiceover": "Tas hitam dengan tali yang dapat diatur.",
    "on_screen_text": ["Warna hitam", "Tali dapat diatur"],
    "caption": "Detail produk ada di tautan affiliate.",
    "cta": "Cek detailnya di tautan.",
    "hashtags": ["#tas", "#fashion"],
    "platform_variants": {
        "tiktok": {"caption": "Lihat detail tas ini."},
        "shopee": {"caption": "Cek produk di sini."},
    },
}


def test_valid_content_is_accepted():
    assert validate_content(CONTENT, PRODUCT) == CONTENT


def test_scene_rejects_unverified_fact_reference():
    bad = {**CONTENT, "scenes": [dict(CONTENT["scenes"][0], fact_refs=["Bahan kulit asli"]),
                                CONTENT["scenes"][1]]}
    with pytest.raises(ValueError, match="exact strings"):
        validate_content(bad, PRODUCT)


def test_scene_durations_must_match_total():
    bad = {**CONTENT, "scenes": [dict(CONTENT["scenes"][0], duration_seconds=8),
                                CONTENT["scenes"][1]]}
    with pytest.raises(ValueError, match="add up"):
        validate_content(bad, PRODUCT)


def test_duration_must_be_between_15_and_30_seconds():
    with pytest.raises(ValueError, match="15 to 30"):
        validate_content({**CONTENT, "duration_seconds": 45}, PRODUCT)
