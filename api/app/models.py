#!/usr/bin/env python3
"""
數據模型定義
Data Models Definition
"""

from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class ExtractMode(str, Enum):
    """提取模式枚舉"""
    COMPREHENSIVE = "comprehensive"
    SIMPLE = "simple"
    FINANCIAL = "financial"
    CUSTOM = "custom"


class NewsCategory(str, Enum):
    """新聞類別枚舉"""
    POLITICS = "政治類"
    FINANCE = "財經類"
    TECHNOLOGY = "科技類"
    SOCIETY = "社會類"
    INTERNATIONAL = "國際類"
    ENTERTAINMENT = "娛樂類"
    SPORTS = "體育類"
    HEALTH = "健康類"
    LIFESTYLE = "生活類"
    MILITARY = "軍事類"
    CROSS_STRAIT = "兩岸類"
    REAL_ESTATE = "房產類"
    AUTOMOTIVE = "汽車類"
    FASHION = "時尚類"
    FORTUNE = "運勢類"
    TAIWAN = "寶島類"
    OPINION = "言論類"
    GENERAL = "綜合類"


class NewsInput(BaseModel):
    """新聞輸入模型"""
    text: str = Field(
        ..., 
        description="新聞文本內容", 
        min_length=10, 
        max_length=10000,
        example="台積電公布2024年第一季財報，營收達189.2億美元，年增16.9%"
    )
    model: Optional[str] = Field(
        default="gemma3:27b", 
        description="使用的 AI 模型",
        example="gemma3:27b"
    )
    temperature: Optional[float] = Field(
        default=0.1, 
        description="模型溫度參數，控制輸出隨機性", 
        ge=0.0, 
        le=1.0,
        example=0.1
    )
    extract_mode: Optional[ExtractMode] = Field(
        default=ExtractMode.COMPREHENSIVE, 
        description="提取模式：comprehensive(全面), simple(簡單), financial(財經), custom(自定義)",
        example="comprehensive"
    )
    
    @validator('text')
    def validate_text(cls, v):
        if not v.strip():
            raise ValueError('新聞文本不能為空')
        return v.strip()


class BatchNewsInput(BaseModel):
    """批量新聞輸入模型"""
    texts: List[str] = Field(
        ..., 
        description="新聞文本列表", 
        min_items=1, 
        max_items=10,
        example=[
            "台積電公布財報，營收創新高",
            "政府宣布新政策，投入500億預算"
        ]
    )
    model: Optional[str] = Field(
        default="gemma3:27b", 
        description="使用的 AI 模型"
    )
    temperature: Optional[float] = Field(
        default=0.1, 
        description="模型溫度參數"
    )
    extract_mode: Optional[ExtractMode] = Field(
        default=ExtractMode.COMPREHENSIVE, 
        description="提取模式"
    )
    
    @validator('texts')
    def validate_texts(cls, v):
        if not v:
            raise ValueError('新聞文本列表不能為空')
        for i, text in enumerate(v):
            if not text.strip():
                raise ValueError(f'第 {i+1} 條新聞文本不能為空')
        return [text.strip() for text in v]


class ClassificationResult(BaseModel):
    """分類結果模型"""
    text: str = Field(description="原始新聞文本")
    predicted_category: str = Field(description="預測的新聞類別")
    confidence: int = Field(description="分類置信度分數")
    classification_scores: Dict[str, int] = Field(description="所有類別的分數")
    timestamp: str = Field(description="分析時間戳")
    
    class Config:
        schema_extra = {
            "example": {
                "text": "台積電公布財報，營收創新高",
                "predicted_category": "財經類",
                "confidence": 2,
                "classification_scores": {"財經類": 2, "科技類": 1},
                "timestamp": "2024-08-06T15:30:00"
            }
        }


class NewsAnalysisResult(BaseModel):
    """新聞分析結果模型"""
    success: bool = Field(description="分析是否成功")
    text: str = Field(description="原始新聞文本")
    predicted_category: str = Field(description="預測的新聞類別")
    confidence: int = Field(description="分類置信度分數")
    classification_scores: Dict[str, int] = Field(description="所有類別的分數")
    response_time: float = Field(description="模型響應時間(秒)")
    parsed_result: Optional[Dict[str, Any]] = Field(description="結構化提取結果")
    suggested_keywords: Optional[List[Dict[str, Any]]] = Field(default=None, description="建議關鍵詞列表")
    error: Optional[str] = Field(description="錯誤信息")
    timestamp: str = Field(description="分析時間戳")
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "text": "台積電公布財報，營收創新高",
                "predicted_category": "財經類",
                "confidence": 2,
                "classification_scores": {"財經類": 2},
                "response_time": 15.67,
                "parsed_result": {
                    "新聞分類": {"主要類別": "財經類"},
                    "時間信息": [{"時間表述": "2024年"}],
                    "組織機構": [{"組織名稱": "台積電"}]
                },
                "error": None,
                "timestamp": "2024-08-06T15:30:00"
            }
        }


class BatchAnalysisResult(BaseModel):
    """批量分析結果模型"""
    total_count: int = Field(description="總處理數量")
    success_count: int = Field(description="成功處理數量")
    results: List[NewsAnalysisResult] = Field(description="詳細結果列表")
    total_time: float = Field(description="總處理時間(秒)")
    
    class Config:
        schema_extra = {
            "example": {
                "total_count": 3,
                "success_count": 3,
                "results": [],
                "total_time": 45.23
            }
        }


class HealthStatus(BaseModel):
    """健康狀態模型"""
    status: str = Field(description="服務狀態")
    timestamp: str = Field(description="檢查時間")
    ollama_host: str = Field(description="Ollama 服務器地址")
    ollama_status: str = Field(description="Ollama 服務狀態")
    supported_categories: int = Field(description="支援的新聞類別數量")
    version: str = Field(description="API 版本")
    uptime: Optional[float] = Field(description="運行時間(秒)")
    
    class Config:
        schema_extra = {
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


class CategoryInfo(BaseModel):
    """類別信息模型"""
    categories: List[str] = Field(description="支援的新聞類別列表")
    total_count: int = Field(description="類別總數")
    details: Dict[str, Dict[str, Any]] = Field(description="類別詳細信息")


class BatchNewsInput(BaseModel):
    """批量新聞輸入模型"""
    texts: List[str] = Field(..., description="新聞文本列表", min_length=1, max_length=10)
    model: Optional[str] = Field(default="gpt-oss:20b", description="使用的AI模型")


class BatchClassificationResult(BaseModel):
    """批量分類結果模型"""
    results: List[ClassificationResult] = Field(..., description="分類結果列表")
    total_processed: int = Field(..., description="處理的文本總數")
    processing_time: float = Field(..., description="處理時間(秒)")
    timestamp: str = Field(..., description="處理時間戳")
    
    class Config:
        schema_extra = {
            "example": {
                "categories": ["政治類", "財經類", "科技類"],
                "total_count": 17,
                "details": {
                    "政治類": {
                        "關鍵詞": ["政府", "政策", "選舉"],
                        "核心實體": ["人物", "組織", "政策"]
                    }
                }
            }
        }


class ErrorResponse(BaseModel):
    """錯誤回應模型"""
    error: Dict[str, Any] = Field(description="錯誤詳情")
    
    class Config:
        schema_extra = {
            "example": {
                "error": {
                    "code": 400,
                    "message": "請求參數錯誤",
                    "path": "/api/v1/analyze",
                    "timestamp": 1691234567.89
                }
            }
        }