#!/usr/bin/env python3
"""
新聞分類路由
News Classification Router
"""

from datetime import datetime
from fastapi import APIRouter, Depends
from app.models import NewsInput, ClassificationResult, CategoryInfo, BatchNewsInput, BatchClassificationResult
from app.services.news_classifier import NewsClassificationService

router = APIRouter()


def get_classifier() -> NewsClassificationService:
    """獲取分類服務實例"""
    return NewsClassificationService()


@router.post(
    "/classify",
    response_model=ClassificationResult,
    summary="新聞分類",
    description="對新聞文本進行自動分類，返回預測類別和置信度",
    responses={
        200: {
            "description": "分類成功",
            "content": {
                "application/json": {
                    "example": {
                        "text": "台積電公布財報，營收創新高",
                        "predicted_category": "財經類",
                        "confidence": 2,
                        "classification_scores": {"財經類": 2, "科技類": 1},
                        "timestamp": "2024-08-06T15:30:00"
                    }
                }
            }
        }
    }
)
async def classify_news(
    news_input: NewsInput,
    classifier: NewsClassificationService = Depends(get_classifier)
):
    """
    新聞分類端點
    
    對輸入的新聞文本進行自動分類，支援17大新聞類別：
    - 政治類、財經類、科技類、社會類、國際類
    - 娛樂類、體育類、健康類、生活類、軍事類
    - 兩岸類、房產類、汽車類、時尚類、運勢類
    - 寶島類、言論類
    
    分類基於關鍵詞匹配算法，返回最匹配的類別和置信度分數。
    """
    predicted_category, confidence, all_scores = classifier.classify_news(news_input.text)
    
    return ClassificationResult(
        text=news_input.text,
        predicted_category=predicted_category,
        confidence=confidence,
        classification_scores=all_scores,
        timestamp=datetime.now().isoformat()
    )


@router.get(
    "/categories",
    response_model=CategoryInfo,
    summary="獲取支援類別",
    description="獲取所有支援的新聞類別及其詳細信息",
    responses={
        200: {
            "description": "成功獲取類別信息",
            "content": {
                "application/json": {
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
            }
        }
    }
)
async def get_categories(
    classifier: NewsClassificationService = Depends(get_classifier)
):
    """
    獲取支援的新聞類別
    
    返回系統支援的所有新聞類別列表，包括：
    - 類別名稱列表
    - 類別總數
    - 每個類別的詳細信息（關鍵詞、核心實體等）
    
    這些信息可用於了解系統的分類能力和優化輸入文本。
    """
    categories_data = classifier.get_categories()
    
    return CategoryInfo(
        categories=list(categories_data.keys()),
        total_count=classifier.get_category_count(),
        details=categories_data
    )


@router.post(
    "/classify/batch",
    response_model=BatchClassificationResult,
    summary="批量新聞分類",
    description="對多條新聞文本進行批量自動分類",
    responses={
        200: {
            "description": "批量分類成功",
            "content": {
                "application/json": {
                    "example": {
                        "results": [
                            {
                                "text": "台積電公布財報",
                                "predicted_category": "財經類",
                                "confidence": 2,
                                "classification_scores": {"財經類": 2},
                                "timestamp": "2024-08-06T15:30:00"
                            }
                        ],
                        "total_processed": 1,
                        "processing_time": 0.5,
                        "timestamp": "2024-08-06T15:30:00"
                    }
                }
            }
        }
    }
)
async def classify_news_batch(
    batch_input: BatchNewsInput,
    classifier: NewsClassificationService = Depends(get_classifier)
):
    """
    批量新聞分類端點
    
    對多條新聞文本進行批量分類處理，提高處理效率。
    支援同時處理多條新聞，每條新聞都會返回獨立的分類結果。
    """
    import time
    start_time = time.time()
    
    results = []
    for text in batch_input.texts:
        predicted_category, confidence, all_scores = classifier.classify_news(text)
        results.append(ClassificationResult(
            text=text,
            predicted_category=predicted_category,
            confidence=confidence,
            classification_scores=all_scores,
            timestamp=datetime.now().isoformat()
        ))
    
    processing_time = time.time() - start_time
    
    return BatchClassificationResult(
        results=results,
        total_processed=len(batch_input.texts),
        processing_time=processing_time,
        timestamp=datetime.now().isoformat()
    )