#!/usr/bin/env python3
"""
新聞分析服務
News Analysis Service
"""

import asyncio
import json
import re
import requests
import time
from datetime import datetime
from typing import Dict, Any, Optional, Tuple
import logging

from app.models import NewsAnalysisResult
from app.services.news_classifier import NewsClassificationService
from config.settings import get_settings
from app.services.prompt_loader import get_analyze_prompt

logger = logging.getLogger(__name__)


class NewsAnalysisService:
    """新聞分析服務"""
    
    def __init__(self):
        """初始化分析服務"""
        self.classifier = NewsClassificationService()
        self.settings = get_settings()
        logger.info("新聞分析服務初始化完成")
    
    async def analyze_single_news(
        self, 
        text: str, 
        model: str, 
        temperature: float, 
        extract_mode: str
    ) -> NewsAnalysisResult:
        """
        分析單條新聞
        
        Args:
            text: 新聞文本
            model: AI 模型名稱
            temperature: 溫度參數
            extract_mode: 提取模式
            
        Returns:
            NewsAnalysisResult: 分析結果
        """
        start_time = time.time()
        
        try:
            # 1. 自動分類
            predicted_category, confidence, all_scores = self.classifier.classify_news(text)
            logger.info(f"新聞分類: {predicted_category} (置信度: {confidence})")
            
            # 2. 生成提示詞
            prompt = self._create_analysis_prompt(text, predicted_category, extract_mode)
            
            # 3. 調用 AI 模型
            response, error = await self._call_ollama_api(model, prompt, temperature)
            
            if error:
                end_time = time.time()
                return NewsAnalysisResult(
                    success=False,
                    text=text,
                    predicted_category=predicted_category,
                    confidence=confidence,
                    classification_scores=all_scores,
                    response_time=end_time - start_time,
                    parsed_result=None,
                    error=error,
                    timestamp=datetime.now().isoformat()
                )
            
            # 4. 解析結果
            parsed_result, parse_error = self._parse_analysis_json(response)
            
            end_time = time.time()
            
            if parse_error:
                return NewsAnalysisResult(
                    success=False,
                    text=text,
                    predicted_category=predicted_category,
                    confidence=confidence,
                    classification_scores=all_scores,
                    response_time=end_time - start_time,
                    parsed_result=None,
                    error=parse_error,
                    timestamp=datetime.now().isoformat()
                )
            
            # 動態關鍵詞（best-effort）
            try:
                from app.services.dynamic_keywords import get_suggested_keywords
                suggested = get_suggested_keywords(text, predicted_category, top_n=10)
            except Exception:
                suggested = []
            return NewsAnalysisResult(
                success=True,
                text=text,
                predicted_category=predicted_category,
                confidence=confidence,
                classification_scores=all_scores,
                response_time=end_time - start_time,
                parsed_result=parsed_result,
                suggested_keywords=suggested,
                error=None,
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            end_time = time.time()
            logger.error(f"新聞分析失敗: {e}")
            return NewsAnalysisResult(
                success=False,
                text=text,
                predicted_category="未知",
                confidence=0,
                classification_scores={},
                response_time=end_time - start_time,
                parsed_result=None,
                error=str(e),
                timestamp=datetime.now().isoformat()
            )
    
    def _create_analysis_prompt(self, text: str, category: str, extract_mode: str) -> str:
        """創建分析提示詞（從 YAML 組合）"""
        parts = get_analyze_prompt()
        instructions = parts.get("instructions", "").strip()
        preamble = parts.get("preamble", "").format(category=category, text=text)
        structure = parts.get("structure", "").format(category=category)
        closing = parts.get("closing", "").strip()
        prompt = "\n".join([p for p in [instructions, preamble, structure, closing] if p])
        return prompt
    
    async def _call_ollama_api(
        self, 
        model: str, 
        prompt: str, 
        temperature: float = 0.1
    ) -> Tuple[Optional[str], Optional[str]]:
        """異步調用 Ollama API"""
        try:
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "top_p": 0.9,
                    "top_k": 40,
                    "num_predict": 3500
                }
            }
            
            # 使用 asyncio 進行異步請求
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, 
                lambda: requests.post(
                    f"{self.settings.ollama_host}/api/generate",
                    json=payload,
                    timeout=self.settings.ollama_timeout
                )
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', ''), None
            else:
                return None, f"HTTP {response.status_code}: {response.text}"
                
        except Exception as e:
            logger.error(f"Ollama API 調用失敗: {e}")
            return None, str(e)
    
    def _parse_analysis_json(self, response_text: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
        """解析分析結果 JSON"""
        try:
            # 清理回應文本
            cleaned_text = response_text.strip()
            cleaned_text = re.sub(r'```json\s*', '', cleaned_text)
            cleaned_text = re.sub(r'```\s*$', '', cleaned_text)
            
            # 查找JSON結構
            json_patterns = [
                r'\{[^{}]*"新聞分類".*?\}(?=\s*$)',
                r'\{.*?"新聞分類".*?\}',
                r'\{.*?\}'
            ]
            
            for pattern in json_patterns:
                matches = re.findall(pattern, cleaned_text, re.DOTALL)
                for match in matches:
                    try:
                        fixed_json = self._fix_json_format(match)
                        parsed = json.loads(fixed_json)
                        
                        # 檢查必要字段
                        required_fields = ["新聞分類", "時間信息", "地點信息"]
                        if any(field in parsed for field in required_fields):
                            return parsed, None
                    except:
                        continue
            
            return None, f"無法解析新聞JSON"
                
        except Exception as e:
            return None, f"解析錯誤: {e}"
    
    def _fix_json_format(self, json_str: str) -> str:
        """修復JSON格式"""
        json_str = json_str.strip()
        
        if not json_str.startswith('{'):
            start_idx = json_str.find('{')
            if start_idx != -1:
                json_str = json_str[start_idx:]
        
        if not json_str.endswith('}'):
            end_idx = json_str.rfind('}')
            if end_idx != -1:
                json_str = json_str[:end_idx + 1]
        
        json_str = json_str.replace('null', '""')
        return json_str