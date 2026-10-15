"""Local LLM integration for TalentOS.

The implementation targets Ollama so resume content remains on the user's
machine. It is optional: callers must gracefully fall back when Ollama or the
configured model is unavailable.
"""

from __future__ import annotations

import json
import os
from typing import Any

import requests


OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://127.0.0.1:11434",
).rstrip("/")

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:7b",
)


def ollama_status() -> dict[str, Any]:
    """Return a safe, fast health check for the local Ollama service."""

    try:
        response = requests.get(
            f"{OLLAMA_URL}/api/tags",
            timeout=2,
        )
        response.raise_for_status()

        models = {
            item.get("name", "")
            for item in response.json().get("models", [])
        }

        return {
            "available": True,
            "model": OLLAMA_MODEL,
            "model_ready": OLLAMA_MODEL in models,
        }

    except requests.RequestException:
        return {
            "available": False,
            "model": OLLAMA_MODEL,
            "model_ready": False,
        }


def generate_grounded_brief(
    context: dict[str, Any],
) -> dict[str, Any] | None:
    """Ask Ollama for a JSON hiring brief grounded only in retrieved evidence."""

    prompt = f"""
You are TalentOS, an assistant supporting a recruiter.

Use only the supplied evidence. Do not invent experience, education,
certifications, employers, dates, or personal/protected attributes. Do not
make a hiring decision or rank a person. State uncertainty when evidence is
absent.

Return valid JSON with exactly these keys:
- candidate_summary: string (max 80 words)
- evidence_highlights: array of 3 concise strings
- interview_questions: array of 3 targeted questions
- next_steps: array of 3 concise actions

Grounded analysis context:
{json.dumps(context, ensure_ascii=False)}
""".strip()

    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "format": "json",
                "stream": False,
                "options": {
                    "temperature": 0.2,
                    "num_predict": 700,
                },
            },
            timeout=90,
        )
        response.raise_for_status()
        payload = json.loads(response.json()["response"])

        return {
            "candidate_summary": str(
                payload.get("candidate_summary", "")
            ).strip(),
            "evidence_highlights": _string_list(
                payload.get("evidence_highlights")
            )[:3],
            "interview_questions": _string_list(
                payload.get("interview_questions")
            )[:3],
            "next_steps": _string_list(
                payload.get("next_steps")
            )[:3],
            "model": OLLAMA_MODEL,
        }

    except (
        requests.RequestException,
        KeyError,
        TypeError,
        ValueError,
        json.JSONDecodeError,
    ):
        return None


def _string_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []

    return [
        str(item).strip()
        for item in value
        if str(item).strip()
    ]
