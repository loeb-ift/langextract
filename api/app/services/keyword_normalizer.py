#!/usr/bin/env python3
"""
Keyword normalization via LLM (one-shot prompt in YAML).
- Input: list of candidate terms (strings)
- Output: list of normalized short nouns (1–4 chars) with same order
Fall back to simple truncation if LLM fails.
"""
from __future__ import annotations

from typing import List, Dict, Any
from pathlib import Path
import json
import re
import requests

from config.settings import get_settings

try:
    import yaml  # type: ignore
except Exception:  # pragma: no cover
    yaml = None

from app.services.prompt_loader import get_normalize_prompt


def _load_normalize_prompt() -> Dict[str, str]:
    return get_normalize_prompt()


def _cleanup_json(text: str) -> Dict[str, Any]:
    text = text.strip()
    text = re.sub(r"```json\s*", "", text)
    text = re.sub(r"```\s*$", "", text)
    m = re.search(r"\{[\s\S]*\}$", text)
    if not m:
        return {"items": []}
    try:
        return json.loads(m.group(0))
    except Exception:
        return {"items": []}


def normalize_terms_via_llm(terms: List[str]) -> List[str]:
    """Normalize candidate terms to 1–4 char nouns using LLM.
    Falls back to truncation when necessary.
    """
    if not terms:
        return []
    settings = get_settings()
    parts = _load_normalize_prompt()
    # Build prompt
    # 批次化：一次送多詞，降低延時/成本
    joined = json.dumps(terms, ensure_ascii=False)
    prompt = "\n".join([
        parts["instructions"],
        parts["oneshot"],
        f"輸入: {joined}",
        f"請輸出: {parts['schema']}"
    ])
    payload = {
        "model": settings.default_model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.2, "top_p": 0.9}
    }
    try:
        resp = requests.post(f"{settings.ollama_host}/api/generate", json=payload, timeout=settings.ollama_timeout)
        resp.raise_for_status()
        data = _cleanup_json(resp.json().get("response", ""))
        items = data.get("items", [])
        out: List[str] = []
        for i, term in enumerate(terms):
            n = ""
            if i < len(items) and isinstance(items[i], dict):
                n = str(items[i].get("normalized", "")).strip()
            if not n:
                n = term[:4]
            out.append(n)
        return out
    except Exception:
        return [t[:4] for t in terms]
