#!/usr/bin/env python3
"""
健康檢查路由
Health Check Router
"""

import time
import requests
from datetime import datetime
from fastapi import APIRouter, HTTPException
from app.models import HealthStatus
from config.settings import get_settings
from app.services.news_classifier import NewsClassificationService

router = APIRouter()

# 服務啟動時間
start_time = time.time()


@router.get(
    "/health",
    response_model=HealthStatus,
    summary="健康檢查",
    description="檢查 API 服務和 Ollama 服務的健康狀態",
    responses={
        200: {
            "description": "服務健康",
            "content": {
                "application/json": {
                    "example": {
                        "status": "healthy",
                        "timestamp": "2024-08-06T15:30:00",
                        "ollama_host": "http://localhost:11434",
                        "ollama_status": "healthy",
                        "supported_categories": 17,
                        "version": "1.0.0",
                        "uptime": 3600.0
                    }
                }
            }
        },
        503: {
            "description": "服務不健康",
            "content": {
                "application/json": {
                    "example": {
                        "status": "unhealthy",
                        "timestamp": "2024-08-06T15:30:00",
                        "ollama_host": "http://localhost:11434",
                        "ollama_status": "unhealthy",
                        "supported_categories": 17,
                        "version": "1.0.0",
                        "uptime": 3600.0
                    }
                }
            }
        }
    }
)
async def health_check():
    """
    健康檢查端點
    
    檢查以下項目：
    - API 服務狀態
    - Ollama 服務連接狀態
    - 支援的新聞類別數量
    - 服務運行時間
    """
    settings = get_settings()
    current_time = datetime.now().isoformat()
    uptime = time.time() - start_time
    
    # 檢查 Ollama 服務狀態
    ollama_status = "healthy"
    try:
        response = requests.get(f"{settings.ollama_host}/api/tags", timeout=5)
        if response.status_code != 200:
            ollama_status = "unhealthy"
    except Exception:
        ollama_status = "unhealthy"
    
    # 確定整體服務狀態
    overall_status = "healthy" if ollama_status == "healthy" else "unhealthy"
    
    health_data = HealthStatus(
        status=overall_status,
        timestamp=current_time,
        ollama_host=settings.ollama_host,
        ollama_status=ollama_status,
        supported_categories=NewsClassificationService().get_category_count(),
        version=settings.app_version,
        uptime=uptime
    )
    
    # 如果服務不健康，返回 503 狀態碼
    if overall_status == "unhealthy":
        raise HTTPException(status_code=503, detail=health_data.dict())
    
    return health_data


@router.get(
    "/ping",
    summary="簡單健康檢查",
    description="快速檢查 API 服務是否響應",
    responses={
        200: {
            "description": "服務正常響應",
            "content": {
                "application/json": {
                    "example": {
                        "message": "pong",
                        "timestamp": "2024-08-06T15:30:00"
                    }
                }
            }
        }
    }
)
async def ping():
    """
    簡單的 ping 檢查
    
    用於快速檢查 API 服務是否正常響應，
    不檢查外部依賴服務。
    """
    return {
        "message": "pong",
        "timestamp": datetime.now().isoformat()
    }