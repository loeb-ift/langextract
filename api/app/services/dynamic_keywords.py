#!/usr/bin/env python3
"""
動態關鍵詞建議服務（最小可用版）
- 依據文章與類別，透過 Ollama 產生建議關鍵詞
- 僅回傳結構化 JSON，可無痛整合到 /smart-extract、/analyze
"""
from __future__ import annotations

import json
import re
import requests
from typing import List, Dict, Any, Optional
from config.settings import get_settings

# 從 YAML 載入動態關鍵詞提示詞與範例 Schema，避免硬編碼
from app.services.prompt_loader import get_dynamic_keywords_prompt

def _load_prompt_and_schema() -> tuple[str, dict]:
    data = get_dynamic_keywords_prompt()
    instructions = data.get('instructions', '') or "你是新聞標註專家。任務：對\"{category}\"新聞，從輸入文章中抽取\"建議關鍵詞\"。僅輸出 JSON。"
    schema_ex = data.get('schema_example') or SCHEMA_EXAMPLE
    if not isinstance(schema_ex, dict):
        schema_ex = SCHEMA_EXAMPLE
    return instructions, schema_ex

SCHEMA_EXAMPLE = {
    "category": "國際類",
    "suggested_keywords": [
        {
            "term": "峰會",
            "normalized": "峰會",
            "present": True,
            "weight": 0.92,
            "evidence": "……在布魯塞爾舉行的歐盟峰會……"
        }
    ]
}


def _clean_response_to_json(text: str) -> Optional[Dict[str, Any]]:
    text = text.strip()
    text = re.sub(r"```json\s*", "", text)
    text = re.sub(r"```\s*$", "", text)
    # 抓可能的 JSON 區塊
    m = re.search(r"\{[\s\S]*\}$", text)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except Exception:
        return None


def get_suggested_keywords(text: str, category: str, top_n: int = 10) -> List[Dict[str, Any]]:
    settings = get_settings()
    instructions, schema_ex = _load_prompt_and_schema()
    prompt = instructions.format(category=category, content=text, schema=json.dumps(schema_ex, ensure_ascii=False))
    payload = {
        "model": settings.default_model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.2, "top_p": 0.9}
    }
    try:
        r = requests.post(f"{settings.ollama_host}/api/generate", json=payload, timeout=settings.ollama_timeout)
        r.raise_for_status()
        resp = r.json().get("response", "")
        data = _clean_response_to_json(resp) or {}
        kws = data.get("suggested_keywords", [])
        # 清理與截斷
        result = []
        # 批次正規化：一次送多詞，減少 LLM 調用次數
        raw_terms: list[str] = []
        items_raw: list[dict] = []
        for k in kws:
            if not isinstance(k, dict):
                continue
            term = str(k.get("term", "")).strip()
            if not term:
                continue
            normalized_raw = str(k.get("normalized", term)).strip()
            raw_terms.append(normalized_raw)
            items_raw.append({"term": term, "normalized_raw": normalized_raw})
        # 調用 LLM 一次性正規化
        normalized_batch: list[str] = []
        if raw_terms:
            try:
                from app.services.keyword_normalizer import normalize_terms_via_llm
                normalized_batch = normalize_terms_via_llm(raw_terms)
            except Exception:
                normalized_batch = [t[:4] for t in raw_terms]
        # 組裝結果
        for (item_raw, normalized) in zip(items_raw, normalized_batch or []):
            if not normalized:
                continue
            present_flag = bool(normalized) and (normalized in text)
            item = {
                "term": item_raw["term"][:40],
                "normalized": normalized[:4],
                "present": present_flag,
                "weight": float(k.get("weight", 0.5)),
                "evidence": str(k.get("evidence", ""))[:160]
            }
            result.append(item)
            if len(result) >= top_n:
                break
        return result
    except Exception:
        return []
