#!/usr/bin/env python3
"""
新聞分析路由
News Analysis Router
"""

import asyncio
import time
from fastapi import APIRouter, Depends, HTTPException
from app.models import NewsInput, BatchNewsInput, NewsAnalysisResult, BatchAnalysisResult
from app.services.news_analyzer import NewsAnalysisService
from app.services.category_extractor import extract_category_info, get_extraction_template

router = APIRouter()


def get_analyzer() -> NewsAnalysisService:
    """獲取分析服務實例"""
    return NewsAnalysisService()


@router.post(
    "/analyze",
    response_model=NewsAnalysisResult,
    summary="新聞分析",
    description="對新聞文本進行完整的結構化分析，包括分類和信息提取",
    responses={
        200: {
            "description": "分析成功",
            "content": {
                "application/json": {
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
            }
        },
        400: {
            "description": "請求參數錯誤"
        },
        500: {
            "description": "分析過程中發生錯誤"
        }
    }
)
async def analyze_news(
    news_input: NewsInput,
    analyzer: NewsAnalysisService = Depends(get_analyzer)
):
    """
    新聞分析端點
    
    對輸入的新聞文本進行完整分析，包括：
    
    1. **自動分類**: 識別新聞類別
    2. **結構化提取**: 提取關鍵信息
       - 新聞分類信息
       - 時間信息
       - 地點信息  
       - 人物信息
       - 組織機構
       - 事件信息
       - 數據統計
       - 關聯分析
    
    支援多種提取模式：
    - `comprehensive`: 全面分析（默認）
    - `simple`: 簡化分析
    - `financial`: 財經專業分析
    - `custom`: 自定義分析
    
    分析過程使用指定的 AI 模型，通常需要 15-30 秒完成。
    """
    try:
        result = await analyzer.analyze_single_news(
            text=news_input.text,
            model=news_input.model,
            temperature=news_input.temperature,
            extract_mode=news_input.extract_mode.value
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"新聞分析失敗: {str(e)}"
        )


@router.post(
    "/analyze/batch",
    response_model=BatchAnalysisResult,
    summary="批量新聞分析",
    description="批量處理多條新聞文本，支援並發分析以提高效率",
    responses={
        200: {
            "description": "批量分析完成",
            "content": {
                "application/json": {
                    "example": {
                        "total_count": 3,
                        "success_count": 3,
                        "results": [],
                        "total_time": 45.23
                    }
                }
            }
        },
        400: {
            "description": "請求參數錯誤"
        },
        413: {
            "description": "批量大小超出限制"
        }
    }
)
async def analyze_batch_news(
    batch_input: BatchNewsInput,
    analyzer: NewsAnalysisService = Depends(get_analyzer)
):
    """
    批量新聞分析端點
    
    同時處理多條新聞文本，特點：
    
    1. **並發處理**: 使用異步並發提高效率
    2. **批量限制**: 最多同時處理 10 條新聞
    3. **統計信息**: 提供成功率和總耗時統計
    4. **錯誤處理**: 單條失敗不影響其他新聞處理
    
    適用場景：
    - 新聞網站批量內容分析
    - 社交媒體內容批量處理
    - 歷史新聞數據分析
    
    注意：批量處理可能需要較長時間，建議合理設置超時時間。
    """
    try:
        start_time = time.time()
        
        # 檢查批量大小限制
        if len(batch_input.texts) > 10:
            raise HTTPException(
                status_code=413,
                detail="批量大小超出限制，最多支援 10 條新聞"
            )
        
        # 並發處理多條新聞
        tasks = []
        for text in batch_input.texts:
            task = analyzer.analyze_single_news(
                text=text,
                model=batch_input.model,
                temperature=batch_input.temperature,
                extract_mode=batch_input.extract_mode.value
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 處理結果，將異常轉換為失敗結果
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                # 創建失敗結果
                failed_result = NewsAnalysisResult(
                    success=False,
                    text=batch_input.texts[i],
                    predicted_category="未知",
                    confidence=0,
                    classification_scores={},
                    response_time=0.0,
                    parsed_result=None,
                    error=str(result),
                    timestamp=time.time()
                )
                processed_results.append(failed_result)
            else:
                processed_results.append(result)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        success_count = sum(1 for result in processed_results if result.success)
        
        return BatchAnalysisResult(
            total_count=len(processed_results),
            success_count=success_count,
            results=processed_results,
            total_time=total_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"批量分析失敗: {str(e)}"
        )