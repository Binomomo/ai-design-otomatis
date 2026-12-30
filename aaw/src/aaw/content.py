"""Fact-grounded short-form affiliate content generation."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from aaw.providers import FreeAIClient
from aaw.usage import TokenLedger


REQUIRED_PRODUCT_FIELDS = {"product_name", "category", "verified_facts", "source_urls", "affiliate_url"}
REQUIRED_OUTPUT_FIELDS = {"hook", "duration_seconds", "scenes", "voiceover", "on_screen_text",
                          "caption", "cta", "hashtags", "platform_variants"}
SCENE_FIELDS = {"duration_seconds", "visual", "voiceover", "on_screen_text", "fact_refs"}


def load_product(path: str | Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Product input must be a JSON object.")
    missing = REQUIRED_PRODUCT_FIELDS - data.keys()
    if missing:
        raise ValueError("Missing product fields: " + ", ".join(sorted(missing)))
    if not isinstance(data["verified_facts"], list) or not data["verified_facts"]:
        raise ValueError("verified_facts must be a non-empty list of sourced, factual strings.")
    if not all(isinstance(x, str) and x.strip() for x in data["verified_facts"]):
        raise ValueError("Every verified fact must be a non-empty string.")
    if not isinstance(data["source_urls"], list) or not data["source_urls"]:
        raise ValueError("source_urls must contain at least one source URL.")
    if not isinstance(data["affiliate_url"], str) or not data["affiliate_url"].startswith(("https://", "http://")):
        raise ValueError("affiliate_url must be an http(s) URL.")
    return data


def build_prompt(product: dict[str, Any]) -> str:
    return """Anda adalah copywriter affiliate fashion Indonesia. Buat satu konsep video pendek.
Gunakan HANYA fakta dalam VERIFIED FACTS. Jangan mengarang bahan, ukuran, kualitas,
harga, diskon, stok, rating, hasil pemakaian, pengalaman pribadi, atau testimoni.
Jika informasi tidak tersedia, hilangkan; jangan menebak. Setiap scene wajib mencantumkan
fact_refs yang merupakan kutipan persis dari VERIFIED FACTS dan mendukung isi scene.
Buat output JSON valid saja, tanpa markdown, dengan bentuk:
{
 "hook":"string", "duration_seconds":20,
 "scenes":[{"duration_seconds":5,"visual":"string","voiceover":"string",
 "on_screen_text":"string","fact_refs":["kutipan fakta persis"]}],
 "voiceover":"string", "on_screen_text":["string"], "caption":"string",
 "cta":"string", "hashtags":["#..."],
 "platform_variants":{"tiktok":{"caption":"string"},"shopee":{"caption":"string"}}
}
Durasi total scene harus 15-30 detik. Bahasa Indonesia natural, persuasif tetapi jujur.
Sertakan disclosure affiliate pada caption bila relevan. Jangan mengklaim sudah mencoba produk.

PRODUCT INPUT:
""" + json.dumps(product, ensure_ascii=False, indent=2)


def validate_content(data: Any, product: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("AI output must be a JSON object.")
    missing = REQUIRED_OUTPUT_FIELDS - data.keys()
    if missing:
        raise ValueError("AI output missing fields: " + ", ".join(sorted(missing)))
    duration = data["duration_seconds"]
    scenes = data["scenes"]
    if not isinstance(duration, int) or not 15 <= duration <= 30:
        raise ValueError("duration_seconds must be an integer from 15 to 30.")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("scenes must be a non-empty list.")
    facts = set(product["verified_facts"])
    scene_total = 0
    for index, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict) or SCENE_FIELDS - scene.keys():
            raise ValueError(f"Scene {index} is missing required fields.")
        seconds = scene["duration_seconds"]
        if not isinstance(seconds, int) or seconds <= 0:
            raise ValueError(f"Scene {index} duration must be a positive integer.")
        scene_total += seconds
        refs = scene["fact_refs"]
        if not isinstance(refs, list) or not refs or any(ref not in facts for ref in refs):
            raise ValueError(f"Scene {index} must cite exact strings from verified_facts.")
        for field in ("visual", "voiceover", "on_screen_text"):
            if not isinstance(scene[field], str) or not scene[field].strip():
                raise ValueError(f"Scene {index} {field} must be a non-empty string.")
    if scene_total != duration:
        raise ValueError("Scene durations must add up to duration_seconds.")
    for field in ("hook", "voiceover", "caption", "cta"):
        if not isinstance(data[field], str) or not data[field].strip():
            raise ValueError(f"{field} must be a non-empty string.")
    if not isinstance(data["on_screen_text"], list) or not data["on_screen_text"]:
        raise ValueError("on_screen_text must be a non-empty list.")
    if not isinstance(data["hashtags"], list) or not all(isinstance(x, str) for x in data["hashtags"]):
        raise ValueError("hashtags must be a list of strings.")
    variants = data["platform_variants"]
    if not isinstance(variants, dict) or not all(
        isinstance(variants.get(p), dict) and isinstance(variants[p].get("caption"), str)
        and variants[p]["caption"].strip() for p in ("tiktok", "shopee")
    ):
        raise ValueError("platform_variants must include TikTok and Shopee captions.")
    return data


def generate_content(product: dict[str, Any], provider: str, ledger: TokenLedger,
                     max_output_tokens: int = 1400) -> tuple[dict[str, Any], dict[str, Any]]:
    generation = FreeAIClient(ledger).generate(provider, build_prompt(product), max_output_tokens)
    try:
        parsed = json.loads(generation.text)
    except json.JSONDecodeError:
        raise ValueError("AI did not return valid JSON; content rejected.") from None
    validated = validate_content(parsed, product)
    usage = {"provider": generation.provider, "model": generation.model,
             "input_tokens": generation.input_tokens, "output_tokens": generation.output_tokens,
             "total_tokens": generation.total_tokens}
    return validated, usage
