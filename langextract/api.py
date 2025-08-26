#!/usr/bin/env python3
"""
LangExtract 核心 API 服務
LangExtract Core API Service
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime

# 設定日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 創建 FastAPI 應用
app = FastAPI(
    title="LangExtract 核心服務",
    description="語言提取和處理核心引擎",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 數據模型
class TextInput(BaseModel):
    """文本輸入模型"""
    text: str
    language: Optional[str] = "auto"
    extract_type: Optional[str] = "entities"

class ExtractionResult(BaseModel):
    """提取結果模型"""
    text: str
    language: str
    entities: List[Dict[str, Any]]
    keywords: List[str]
    summary: str
    timestamp: str

class HealthResponse(BaseModel):
    """健康檢查響應模型"""
    status: str
    timestamp: str
    version: str
    uptime: float

# 全局變數
start_time = datetime.now()

@app.get("/", summary="API 首頁")
async def root():
    """API 首頁"""
    return {
        "message": "歡迎使用 LangExtract 核心服務",
        "version": "1.0.0",
        "description": "語言提取和處理核心引擎",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", response_model=HealthResponse, summary="健康檢查")
async def health_check():
    """健康檢查端點"""
    uptime = (datetime.now() - start_time).total_seconds()
    
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0",
        uptime=uptime
    )

@app.post("/api/extract", response_model=ExtractionResult, summary="文本提取")
async def extract_text(input_data: TextInput):
    """
    文本提取端點
    
    執行語言提取和處理，包括：
    - 實體識別
    - 關鍵詞提取
    - 文本摘要
    - 語言檢測
    """
    try:
        # 模擬語言檢測
        detected_language = input_data.language if input_data.language != "auto" else "zh-TW"
        
        # 模擬實體提取
        entities = [
            {"text": "範例實體", "label": "ORG", "start": 0, "end": 4},
            {"text": "測試", "label": "MISC", "start": 5, "end": 7}
        ]
        
        # 模擬關鍵詞提取
        keywords = ["語言提取", "文本處理", "自然語言"]
        
        # 模擬摘要生成
        summary = f"這是對輸入文本的摘要：{input_data.text[:50]}..."
        
        return ExtractionResult(
            text=input_data.text,
            language=detected_language,
            entities=entities,
            keywords=keywords,
            summary=summary,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        logger.error(f"文本提取錯誤: {e}")
        raise HTTPException(status_code=500, detail=f"提取失敗: {str(e)}")

@app.get("/api/languages", summary="支援的語言")
async def get_supported_languages():
    """獲取支援的語言列表"""
    return {
        "languages": [
            {"code": "zh-TW", "name": "繁體中文"},
            {"code": "zh-CN", "name": "簡體中文"},
            {"code": "en", "name": "English"},
            {"code": "ja", "name": "日本語"},
            {"code": "ko", "name": "한국어"}
        ],
        "total": 5
    }

@app.get("/api/models", summary="可用模型")
async def get_available_models():
    """獲取可用的處理模型"""
    return {
        "models": [
            {"name": "entity_extractor", "version": "1.0.0", "type": "NER"},
            {"name": "keyword_extractor", "version": "1.0.0", "type": "Keyword"},
            {"name": "summarizer", "version": "1.0.0", "type": "Summary"},
            {"name": "language_detector", "version": "1.0.0", "type": "Language"}
        ],
        "total": 4
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8085)