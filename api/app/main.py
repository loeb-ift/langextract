"""
新聞分析 API 主應用程式
News Analysis API Main Application
"""

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import time
from typing import Dict, Any

# 導入本地模組
from app.models import *
from app.services.news_classifier import NewsClassificationService
from app.services.news_analyzer import NewsAnalysisService
from app.routers import analysis, classification, health, smart_extraction, admin
from config.settings import get_settings

# 導入 LangExtract 核心功能
try:
    import langextract
    LANGEXTRACT_AVAILABLE = True
    print("✅ LangExtract 核心模組載入成功")
except ImportError as e:
    LANGEXTRACT_AVAILABLE = False
    print(f"⚠️ LangExtract 核心模組載入失敗: {e}")

# 設定日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 全局變數
news_service: NewsAnalysisService = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """應用程式生命週期管理"""
    # 啟動時初始化
    global news_service
    settings = get_settings()
    
    logger.info(f"🚀 啟動新聞分析 API 服務...")
    logger.info(f"📋 Ollama 主機: {settings.ollama_host}")
    logger.info(f"🤖 默認模型: {settings.default_model}")
    
    # 初始化服務
    news_service = NewsAnalysisService()
    
    # 驗證 Ollama 連接
    from config.settings import validate_settings
    if not validate_settings():
        logger.error("❌ Ollama 服務器連接失敗，請檢查配置")
    
    logger.info("✅ 服務初始化完成")
    
    yield
    
    # 關閉時清理
    logger.info("🛑 關閉新聞分析 API 服務...")


# 創建 FastAPI 應用
def create_app() -> FastAPI:
    """創建 FastAPI 應用實例"""
    settings = get_settings()
    
    app = FastAPI(
        title=settings.app_name,
        description=settings.app_description,
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
        contact={
            "name": "新聞分析 API 支援",
            "email": "support@newsapi.com",
        },
        license_info={
            "name": "MIT License",
            "url": "https://opensource.org/licenses/MIT",
        },
        servers=[
            {
                "url": f"http://{settings.host}:{settings.port}",
                "description": "開發環境"
            }
        ]
    )
    
    # 添加中間件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 添加請求日誌中間件
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        
        logger.info(
            f"{request.method} {request.url.path} - "
            f"Status: {response.status_code} - "
            f"Time: {process_time:.3f}s"
        )
        
        return response
    
    # 添加路由
    app.include_router(health.router, prefix="/api/v1", tags=["健康檢查"])
    app.include_router(classification.router, prefix="/api/v1", tags=["新聞分類"])
    app.include_router(analysis.router, prefix="/api/v1", tags=["新聞分析"])
    app.include_router(admin.router, prefix="/api/v1", tags=["管理"])

    app.include_router(smart_extraction.router, prefix="/api/v1", tags=["智能提取"])
    
    # 如果 LangExtract 可用，添加核心功能路由
    if LANGEXTRACT_AVAILABLE:
        from langextract.api import app as langextract_app
        app.mount("/langextract", langextract_app)
    
    # 根路由
    @app.get("/", summary="API 首頁", description="獲取 API 基本信息")
    async def root():
        """API 首頁"""
        return {
            "message": f"歡迎使用 {settings.app_name}",
            "version": settings.app_version,
            "description": settings.app_description,
            "docs": "/docs",
            "redoc": "/redoc",
            "health": "/api/v1/health",
            "ollama_host": settings.ollama_host,
            "supported_categories": 17,
            "langextract_available": LANGEXTRACT_AVAILABLE,
            "langextract_api": "/langextract" if LANGEXTRACT_AVAILABLE else None
        }
    
    # 全局異常處理
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.status_code,
                    "message": exc.detail,
                    "path": str(request.url.path),
                    "timestamp": time.time()
                }
            }
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logger.error(f"未處理的異常: {exc}")
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": 500,
                    "message": "內部服務器錯誤",
                    "path": str(request.url.path),
                    "timestamp": time.time()
                }
            }
        )
    
    return app


# 創建應用實例
app = create_app()


def get_news_service() -> NewsAnalysisService:
    """獲取新聞分析服務實例"""
    global news_service
    if news_service is None:
        news_service = NewsAnalysisService()
    return news_service


if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower()
    )