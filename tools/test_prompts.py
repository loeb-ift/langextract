#!/usr/bin/env python3
"""
CLI: quick test for prompts
Usage:
  python tools/test_prompts.py --action dynamic --text "..."
  python tools/test_prompts.py --action analyze --text "..."
  python tools/test_prompts.py --action normalize --terms 騎樓停車 停車規定 開罰
"""
import argparse
import json
from typing import List
import requests

API = "http://localhost:8085"


def call(path: str, payload: dict) -> dict:
  r = requests.post(f"{API}{path}", json=payload, timeout=300)
  r.raise_for_status()
  return r.json()


def main():
  p = argparse.ArgumentParser()
  p.add_argument("--action", required=True, choices=["dynamic", "analyze", "normalize"])  # type: ignore
  p.add_argument("--text", default="")
  p.add_argument("--terms", nargs="*", default=[])
  args = p.parse_args()

  if args.action == "dynamic":
    out = call("/api/v1/smart-extract", {"text": args.text})
    print(json.dumps(out.get("suggested_keywords", []), ensure_ascii=False, indent=2))
  elif args.action == "analyze":
    out = call("/api/v1/analyze", {"text": args.text})
    print(json.dumps(out.get("suggested_keywords", []), ensure_ascii=False, indent=2))
  else:
    # normalize: send via dedicated service call by reusing dynamic endpoint flow
    # Here we just POST to smart-extract and show normalized terms.
    # For native normalize API, implement a dedicated router if needed.
    payload = {"text": "、".join(args.terms)}
    out = call("/api/v1/smart-extract", payload)
    print(json.dumps(out.get("suggested_keywords", []), ensure_ascii=False, indent=2))

if __name__ == "__main__":
  main()
