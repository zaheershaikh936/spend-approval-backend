from __future__ import annotations

import json
import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.auth.dependencies import get_current_user
from src.users.models import User
from src.core.config import settings

router = APIRouter(prefix="/ai", tags=["ai"])

# ---------------------------------------------------------------------------
# Shared Grok helper
# ---------------------------------------------------------------------------

GROQ_BASE = "https://api.groq.com/openai/v1"
GROQ_MODEL = "openai/gpt-oss-20b"


async def _grok(prompt: str, system: str) -> str:
    """Call the Groq API (OpenAI-compatible) and return the raw text response."""
    if not settings.GROQ_API_KEY:
        raise HTTPException(status_code=503, detail="AI features not configured (missing GROQ_API_KEY)")

    headers = {
        "Authorization": f"Bearer {settings.GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.4,
        "max_tokens": 400,
    }
    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(f"{GROQ_BASE}/chat/completions", headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()


def _parse_json(text: str) -> dict:
    """Extract JSON from a response that may have markdown fences."""
    # Strip ```json ... ``` fences if present
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())


# ---------------------------------------------------------------------------
# Endpoint 1 — AI Description Writer
# ---------------------------------------------------------------------------

class ExpandDescriptionRequest(BaseModel):
    description: str
    category: str = ""


class ExpandDescriptionResponse(BaseModel):
    description: str
    business_reason: str


@router.post("/expand-description", response_model=ExpandDescriptionResponse)
async def expand_description(
    body: ExpandDescriptionRequest,
    current_user: User = Depends(get_current_user),
):
    system = (
        "You are a corporate finance assistant helping employees write clear, professional "
        "spend-approval requests. Be concise and factual. Never invent details."
    )
    category_hint = f" (category: {body.category})" if body.category else ""
    prompt = (
        f"An employee has written this short description for a spend request{category_hint}:\n"
        f"\"{body.description}\"\n\n"
        "Expand it into:\n"
        "1. `description` — 1-2 clear, specific sentences about exactly WHAT is being purchased.\n"
        "2. `business_reason` — 2-3 sentences explaining the operational need, business impact, or ROI.\n\n"
        'Respond ONLY with valid JSON: {"description": "...", "business_reason": "..."}'
    )
    raw = await _grok(prompt, system)
    try:
        data = _parse_json(raw)
        return ExpandDescriptionResponse(
            description=data["description"],
            business_reason=data["business_reason"],
        )
    except Exception:
        raise HTTPException(status_code=502, detail="AI returned an unexpected response")


# ---------------------------------------------------------------------------
# Endpoint 2 — Request Quality Scorer
# ---------------------------------------------------------------------------

class ScoreRequestBody(BaseModel):
    description: str
    business_reason: str
    amount: float
    currency: str = "USD"
    category: str = ""


class ScoreRequestResponse(BaseModel):
    score: int          # 1-10
    verdict: str        # "good" | "needs_work" | "poor"
    feedback: list[str] # 1-3 actionable tips


@router.post("/score-request", response_model=ScoreRequestResponse)
async def score_request(
    body: ScoreRequestBody,
    current_user: User = Depends(get_current_user),
):
    system = (
        "You are a strict but fair corporate finance reviewer. "
        "Score spend-approval requests on how well-justified they are. Be brief and actionable."
    )
    category_hint = f"\nCategory: {body.category}" if body.category else ""
    prompt = (
        f"Score this spend request:\n"
        f"Description: {body.description}\n"
        f"Business Reason: {body.business_reason}\n"
        f"Amount: {body.amount} {body.currency}{category_hint}\n\n"
        "Scoring guide:\n"
        "  8-10 = well justified, specific, clear ROI or operational need\n"
        "  5-7  = adequate but could be stronger\n"
        "  1-4  = vague, missing key details, or hard to justify\n\n"
        "Return ONLY valid JSON:\n"
        '{"score": <1-10 integer>, "verdict": "good"|"needs_work"|"poor", '
        '"feedback": ["tip1", "tip2"]}'
    )
    raw = await _grok(prompt, system)
    try:
        data = _parse_json(raw)
        score = int(data["score"])
        verdict = data.get("verdict", "needs_work")
        if score >= 8:
            verdict = "good"
        elif score >= 5:
            verdict = "needs_work"
        else:
            verdict = "poor"
        return ScoreRequestResponse(
            score=score,
            verdict=verdict,
            feedback=data.get("feedback", [])[:3],
        )
    except Exception:
        raise HTTPException(status_code=502, detail="AI returned an unexpected response")
