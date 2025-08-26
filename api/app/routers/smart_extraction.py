#!/usr/bin/env python3
"""
智能提取路由 - 自動分類並提取結構化信息
Smart Extraction Router - Auto classify and extract structured information
"""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional

from app.services.news_classifier import NewsClassificationService
from app.services.category_extractor import extract_category_info
from app.services.dynamic_keywords import get_suggested_keywords

logger = logging.getLogger(__name__)

router = APIRouter()

# 初始化服務
classifier = NewsClassificationService()


class SmartExtractionRequest(BaseModel):
    """智能提取請求模型"""
    text: str
    force_category: Optional[str] = None  # 可選：強制指定分類


class SmartExtractionResponse(BaseModel):
    """智能提取響應模型"""
    success: bool
    original_text: str
    detected_category: str
    confidence: int
    all_category_scores: Dict[str, int]
    extracted_info: Dict[str, Any]
    suggested_keywords: Optional[list[dict]] = None
    message: str


@router.post("/smart-extract", response_model=SmartExtractionResponse)
async def smart_extract(request: SmartExtractionRequest):
    """
    智能提取：自動分類並提取結構化信息
    
    流程：
    1. 自動判斷文章類別
    2. 根據類別提取對應的結構化信息
    3. 返回完整結果
    """
    try:
        text = request.text.strip()
        if not text:
            raise HTTPException(status_code=400, detail="文本內容不能為空")
        
        # 步驟1: 自動分類（除非強制指定分類）
        if request.force_category:
            detected_category = request.force_category
            confidence = 100
            all_scores = {request.force_category: 100}
            logger.info(f"使用強制指定分類: {detected_category}")
        else:
            detected_category, confidence, all_scores = classifier.classify_news(text)
            logger.info(f"自動檢測分類: {detected_category} (置信度: {confidence})")
        
        # 步驟2: 根據分類提取結構化信息
        extraction_result = extract_category_info(text, detected_category)
        if not extraction_result.get("success", False):
            raise HTTPException(
                status_code=500,
                detail=f"信息提取失敗: {extraction_result.get('error', '未知錯誤')}"
            )
        # 動態關鍵詞（best-effort，不影響主流程）
        suggested = []
        try:
            suggested = get_suggested_keywords(text, detected_category, top_n=10)
        except Exception:
            suggested = []
        # 步驟3: 組裝完整響應
        response = SmartExtractionResponse(
            success=True,
            original_text=text,
            detected_category=detected_category,
            confidence=confidence,
            all_category_scores=all_scores,
            extracted_info=extraction_result.get("extracted_info", {}),
            suggested_keywords=suggested,
            message=f"成功分析為{detected_category}，並提取了結構化信息"
        )
        
        logger.info(f"智能提取完成: {detected_category}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"智能提取失敗: {str(e)}")
        raise HTTPException(status_code=500, detail=f"處理失敗: {str(e)}")


@router.post("/demo-extract")
async def demo_extract():
    """
    演示智能提取功能
    使用預設的示例文本進行演示
    """
    try:
        demo_cases = [
            {
                "text": "行政院長陳建仁於2024年3月10日在立法院接受質詢時表示，政府將推動數位轉型政策，預計投入500億元預算。",
                "expected_category": "政治類"
            },
            {
                "text": "台積電公布2024年第一季財報，營收達189.2億美元，年增16.9%，董事長劉德音表示AI需求強勁。",
                "expected_category": "財經類"
            },
            {
                "text": "金馬獎影后桂綸鎂將於2024年5月在坎城影展首映新作《時光倒流》，該片由侯孝賢執導。",
                "expected_category": "娛樂類"
            }
        ]
        
        results = []
        for case in demo_cases:
            request = SmartExtractionRequest(text=case["text"])
            result = await smart_extract(request)
            results.append({
                "expected_category": case["expected_category"],
                "result": result
            })
        
        return {
            "success": True,
            "message": "演示完成",
            "demo_count": len(results),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"演示失敗: {str(e)}")
        raise HTTPException(status_code=500, detail=f"演示失敗: {str(e)}")


@router.get("/extraction-categories")
async def get_extraction_categories():
    """獲取支持的提取分類（含擴展類別）"""
    try:
        categories = classifier.get_categories()
        # 合併擴展提取模板（AI 產業/半導體/能源）
        from app.services.category_extractor import category_extractor
        extended = category_extractor.get_supported_categories()
        # 整理分類信息
        category_info = {}
        for category, config in categories.items():
            category_info[category] = {
                "keywords": config["關鍵詞"][:5],
                "core_entities": config["核心實體"],
                "keyword_count": len(config["關鍵詞"])
            }
        # 附加提取專用大類
        for cat in extended:
            if cat not in category_info:
                category_info[cat] = {
                    "keywords": [],
                    "core_entities": [],
                    "keyword_count": 0
                }
        return {
            "success": True,
            "total_categories": len(category_info),
            "categories": category_info
        }
    except Exception as e:
        logger.error(f"獲取分類信息失敗: {str(e)}")
        raise HTTPException(status_code=500, detail=f"獲取分類失敗: {str(e)}")

# 原本函數保留名稱，避免路由重複定義
@router.get("/extraction-categories-old")
async def get_extraction_categories():
    """獲取支持的提取分類"""
    try:
        categories = classifier.get_categories()
        
        # 整理分類信息
        category_info = {}
        for category, config in categories.items():
            category_info[category] = {
                "keywords": config["關鍵詞"][:5],  # 只顯示前5個關鍵詞
                "core_entities": config["核心實體"],
                "keyword_count": len(config["關鍵詞"])
            }
        
        return {
            "success": True,
            "total_categories": len(category_info),
            "categories": category_info
        }
        
    except Exception as e:
        logger.error(f"獲取分類信息失敗: {str(e)}")
        raise HTTPException(status_code=500, detail=f"獲取分類失敗: {str(e)}")


@router.post("/batch-smart-extract")
async def batch_smart_extract(texts: list[str]):
    """
    批量智能提取
    對多個文本進行批量分類和信息提取
    """
    try:
        if not texts:
            raise HTTPException(status_code=400, detail="文本列表不能為空")
        
        if len(texts) > 10:
            raise HTTPException(status_code=400, detail="批量處理最多支持10個文本")
        
        results = []
        for i, text in enumerate(texts):
            try:
                request = SmartExtractionRequest(text=text)
                result = await smart_extract(request)
                results.append({
                    "index": i,
                    "success": True,
                    "result": result
                })
            except Exception as e:
                results.append({
                    "index": i,
                    "success": False,
                    "error": str(e),
                    "text": text
                })
        
        success_count = sum(1 for r in results if r["success"])
        
        return {
            "success": True,
            "total_count": len(texts),
            "success_count": success_count,
            "failed_count": len(texts) - success_count,
            "results": results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"批量智能提取失敗: {str(e)}")
        raise HTTPException(status_code=500, detail=f"批量處理失敗: {str(e)}")


@router.get("/health")
async def health_check():
    """健康檢查"""
    try:
        # 測試分類器
        test_text = "測試文本"
        category, confidence, scores = classifier.classify_news(test_text)
        
        return {
            "success": True,
            "message": "智能提取服務正常",
            "classifier_status": "正常",
            "supported_categories": len(classifier.get_categories()),
            "test_classification": {
                "category": category,
                "confidence": confidence
            }
        }
    except Exception as e:
        logger.error(f"健康檢查失敗: {str(e)}")
        raise HTTPException(status_code=500, detail=f"服務異常: {str(e)}")