#!/usr/bin/env python3
"""
管理端點：重新載入 Prompts
"""
from fastapi import APIRouter
from typing import Dict
from app.services.prompt_loader import invalidate_cache

router = APIRouter()

# 簡單的 in-process 記憶旗標，可供服務層檢查是否需要重新載入
PROMPTS_VERSION: Dict[str, int] = {"dynamic_keywords": 1, "analyze": 1}

@router.post("/admin/reload-prompts")
async def reload_prompts():
    """通知服務重新載入 prompts：清除快取並遞增版本號。"""
    invalidate_cache()
    for k in PROMPTS_VERSION:
        PROMPTS_VERSION[k] += 1
    return {"success": True, "prompts_version": PROMPTS_VERSION}
