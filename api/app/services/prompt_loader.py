#!/usr/bin/env python3
"""
Prompt loader with simple file cache and invalidation.
Loads YAML prompt files from api/prompts/ and caches parsed content
until explicitly invalidated via invalidate_cache().
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Tuple
import threading

try:
    import yaml  # type: ignore
except Exception:  # pragma: no cover
    yaml = None  # will fail gracefully at runtime

# Thread-safe in-process cache
_cache_lock = threading.Lock()
_cache: Dict[str, Tuple[float, Dict[str, Any]]] = {}

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"


def _load_yaml_file(path: Path) -> Dict[str, Any]:
    if yaml is None:
        raise RuntimeError("PyYAML not available. Please install pyyaml.")
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
        if not isinstance(data, dict):
            raise ValueError(f"Invalid YAML structure in {path}")
        return data


def _get_cached(key: str, path: Path) -> Dict[str, Any]:
    mtime = path.stat().st_mtime
    with _cache_lock:
        hit = _cache.get(key)
        if hit and hit[0] == mtime:
            return hit[1]
        data = _load_yaml_file(path)
        _cache[key] = (mtime, data)
        return data


def invalidate_cache() -> None:
    """Invalidate all cached prompts. Next request will reload from disk."""
    with _cache_lock:
        _cache.clear()


def get_analyze_prompt() -> Dict[str, Any]:
    """Return analyze prompt parts: instructions/preamble/structure/closing.
    Raises if file missing or invalid.
    """
    path = PROMPTS_DIR / "analyze_prompt.yaml"
    data = _get_cached("analyze_prompt", path)
    return {
        "instructions": str(data.get("instructions", "")).strip(),
        "preamble": str(data.get("preamble", "")).strip(),
        "structure": str(data.get("structure", "")).strip(),
        "closing": str(data.get("closing", "")).strip(),
    }

def get_dynamic_keywords_prompt() -> Dict[str, Any]:
    """Return dynamic keywords prompt parts from YAML (instructions + schema_example)."""
    path = PROMPTS_DIR / "dynamic_keywords.yaml"
    data = _get_cached("dynamic_keywords_prompt", path)
    return {
        "instructions": str(data.get("instructions", "")).strip(),
        "schema_example": data.get("schema_example", {}),
    }

def get_normalize_prompt() -> Dict[str, str]:
    """Return normalize keyword prompt parts (instructions/oneshot/schema).
    Select variant by env var NORMALIZE_LANG: zh (default), en, zh-CN/zh-TW.
    """
    import os
    lang = (os.getenv("NORMALIZE_LANG", "zh").lower()).strip()
    fname = "normalize_keyword.yaml"
    if lang in ("en",):
        fname = "normalize_keyword_en.yaml"
    elif lang in ("zh-cn", "cn", "sc"):  # simplified Chinese variant if present
        fname = "normalize_keyword_zh.yaml"
    path = PROMPTS_DIR / fname
    # fallback to default if selected file missing
    if not path.exists():
        path = PROMPTS_DIR / "normalize_keyword.yaml"
    data = _get_cached(f"normalize_keyword_prompt:{path.name}", path)
    return {
        "instructions": str(data.get("instructions", "")).strip(),
        "oneshot": str(data.get("oneshot_examples", "")).strip(),
        "schema": str(data.get("schema", "")).strip(),
    }
