import os
import json
import pytest
from fastapi.testclient import TestClient

# Import FastAPI app
from app.main import app

client = TestClient(app)

BASE_PATH = "/api/v1"


def test_ping_ok():
    resp = client.get(f"{BASE_PATH}/ping")
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data.get("message") == "pong"
    assert "timestamp" in data


def test_health_allows_unhealthy():
    """
    /health 會嘗試連到 Ollama。若連不上，應回 503（API 仍正常）。
    測試允許 200 或 503，避免因環境不同導致失敗。
    """
    resp = client.get(f"{BASE_PATH}/health")
    assert resp.status_code in (200, 503), resp.text


def test_classify_ok():
    payload = {
        "text": "台積電公布2025年第二季財報，營收年增20%，受惠AI晶片需求強勁。",
        "model": "gpt-oss:20b",
    }
    resp = client.post(f"{BASE_PATH}/classify", json=payload)
    assert resp.status_code == 200, resp.text
    data = resp.json()
    for key in [
        "text",
        "predicted_category",
        "confidence",
        "classification_scores",
        "timestamp",
    ]:
        assert key in data, f"missing key: {key}"


def test_classify_batch_ok():
    payload = {
        "texts": [
            "台股加權指數收漲120點，外資連三日買超。",
            "央行宣布升息半碼，壓抑房市過熱。",
            "半導體上游報價上調，晶圓代工廠接單暢旺。",
        ],
        "model": "gpt-oss:20b",
    }
    resp = client.post(f"{BASE_PATH}/classify/batch", json=payload)
    assert resp.status_code == 200, resp.text
    data = resp.json()
    for key in ["results", "total_processed", "processing_time", "timestamp"]:
        assert key in data, f"missing key: {key}"
    assert data["total_processed"] == len(payload["texts"])  # 基本一致性


@pytest.mark.skipif(os.getenv("RUN_ANALYZE") != "1", reason="RUN_ANALYZE!=1: skip integration-dependent analyze")
def test_analyze_ok_when_enabled():
    payload = {
        "text": "美國聯準會釋出最新會議紀要，強調通膨仍偏高，市場預期年底僅降息一碼；美股盤中震盪。",
        "model": "gpt-oss:20b",
    }
    resp = client.post(f"{BASE_PATH}/analyze", json=payload)
    # 若 Ollama 不可達，可能回 503；這裡在啟用時要求 200，當作整合測試
    assert resp.status_code == 200, resp.text
    data = resp.json()
    for key in [
        "success",
        "text",
        "predicted_category",
        "confidence",
        "classification_scores",
        "timestamp",
    ]:
        assert key in data, f"missing key: {key}"


# 負向測試

def test_negative_invalid_json():
    # 故意用 data 傳遞錯誤 JSON 字串
    bad = '{"text":"缺右引號}'
    resp = client.post(
        f"{BASE_PATH}/analyze",
        data=bad,
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code in (400, 415, 422)


def test_negative_short_text():
    payload = {"text": "短", "model": "gpt-oss:20b"}
    resp = client.post(f"{BASE_PATH}/analyze", json=payload)
    assert resp.status_code == 422


def test_negative_batch_over_limit():
    payload = {"texts": [str(i) for i in range(11)], "model": "gpt-oss:20b"}
    resp = client.post(f"{BASE_PATH}/classify/batch", json=payload)
    assert resp.status_code == 422
