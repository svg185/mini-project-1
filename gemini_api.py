from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import List

import requests


class GeminiAPIError(Exception):
    """Raised when Gemini API call fails."""


@dataclass
class GeminiAnswer:
    answer: str
    points: List[str]


def _extract_text(payload: dict) -> str:
    candidates = payload.get("candidates", [])
    if not candidates:
        return ""

    parts = candidates[0].get("content", {}).get("parts", [])
    texts = [part.get("text", "") for part in parts if part.get("text")]
    return "\n".join(texts).strip()


def _parse_json_text(text: str) -> GeminiAnswer:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.replace("json\n", "", 1).strip()

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return GeminiAnswer(answer=text.strip(), points=[])

    answer = str(data.get("answer", "")).strip()
    points = [str(item).strip() for item in data.get("points", []) if str(item).strip()]
    return GeminiAnswer(answer=answer or "No answer generated.", points=points[:5])


def gemini_search(query: str) -> GeminiAnswer:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash").strip()

    if not api_key:
        raise GeminiAPIError("GEMINI_API_KEY is missing. Set it in your environment.")

    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    params = {"key": api_key}

    prompt = (
        "You are a search assistant. Answer the user query clearly in plain text. "
        "Return STRICT JSON with keys: answer (string), points (array of max 5 short bullet strings). "
        f"User query: {query}"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 700,
        },
    }

    try:
        response = requests.post(endpoint, params=params, json=payload, timeout=12)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise GeminiAPIError("Gemini API request failed.") from exc

    text = _extract_text(response.json())
    if not text:
        raise GeminiAPIError("Gemini returned an empty response.")

    return _parse_json_text(text)