#!/usr/bin/env python3
"""
Benchmark for keyword normalization: per-item vs batch.

Runs normalize_terms_via_llm on the same list of candidate terms in two modes:
- per-item: one LLM call per term
- batch: one LLM call for all terms

Outputs a JSON-style summary with timings and results.

Usage:
  python tools/benchmark_normalize.py

Note:
  Requires API model configured via OLLAMA_HOST and DEFAULT_MODEL in settings.
"""
from __future__ import annotations

import json
import os
import time
from typing import List

# Ensure project import
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / 'api'))

from app.services.keyword_normalizer import normalize_terms_via_llm  # type: ignore


def candidates() -> List[str]:
  # Mixed candidate terms from two test texts, including composite/long phrases
  return [
    "自家騎樓停車", "騎樓違停", "停車規定", "開罰", "罰款", "50公分", "女轟警", "知法玩法",
    "政大宿舍", "捷運工程", "破舊老舊", "校方回應", "頂尖大學印象", "管理條例", "補助政策"
  ]


def run_per_item(terms: List[str]) -> List[str]:
  outs: List[str] = []
  for t in terms:
    outs.extend(normalize_terms_via_llm([t]))
  return outs


def run_batch(terms: List[str]) -> List[str]:
  return normalize_terms_via_llm(terms)


def main():
  terms = candidates()
  # Warmup (optional)
  _ = normalize_terms_via_llm([terms[0]])

  t0 = time.perf_counter()
  per_item = run_per_item(terms)
  t1 = time.perf_counter()

  t2 = time.perf_counter()
  batch = run_batch(terms)
  t3 = time.perf_counter()

  report = {
    "env": {
      "NORMALIZE_LANG": os.getenv("NORMALIZE_LANG", "zh"),
    },
    "counts": {
      "terms": len(terms),
      "llm_calls_per_item": len(terms),
      "llm_calls_batch": 1
    },
    "timing_seconds": {
      "per_item": round(t1 - t0, 3),
      "batch": round(t3 - t2, 3),
      "speedup": round(((t1 - t0) / (t3 - t2)) if (t3 - t2) > 0 else 0, 2)
    },
    "terms": terms,
    "per_item_normalized": per_item,
    "batch_normalized": batch
  }
  print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
  main()
