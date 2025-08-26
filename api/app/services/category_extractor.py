#!/usr/bin/env python3
"""
分類信息提取服務
Category-specific Information Extraction Service
"""

import json
import requests
from typing import Dict, List, Any, Optional
from config.settings import get_settings

settings = get_settings()


class CategoryExtractor:
    """分類信息提取器"""
    
    def __init__(self):
        self.extraction_templates = {
            "政治": {
                "fields": ["時間", "人物", "地點", "組織", "政策", "金額"],
                "attributes": {
                    "時間": ["類型", "場合", "性質"],
                    "人物": ["職位", "角色", "黨籍"],
                    "地點": ["類型", "功能", "層級"],
                    "組織": ["類型", "層級", "職能"],
                    "政策": ["領域", "預算", "影響"],
                    "金額": ["用途", "幣別", "來源"]
                }
            },
            "財經": {
                "fields": ["時間", "組織", "人物", "金額", "數據", "趨勢"],
                "attributes": {
                    "時間": ["類型", "性質", "期間"],
                    "組織": ["類型", "產業", "規模"],
                    "人物": ["職位", "角色", "影響力"],
                    "金額": ["類型", "幣別", "比較"],
                    "數據": ["類型", "比較基準", "意義"],
                    "趨勢": ["領域", "影響", "預測"]
                }
            },
            "AI 產業": {
                "fields": ["時間", "組織", "產品", "投資", "算力", "應用"],
                "attributes": {
                    "時間": ["類型", "階段"],
                    "組織": ["廠商", "雲端/本地", "區域"],
                    "產品": ["類型", "規格", "型號"],
                    "投資": ["金額", "用途", "來源"],
                    "算力": ["GPU 型號", "數量", "節點"],
                    "應用": ["行業", "場景", "成效"]
                }
            },
            "半導體": {
                "fields": ["時間", "公司", "製程節點", "產能", "投資", "產品"],
                "attributes": {
                    "時間": ["類型", "里程碑"],
                    "公司": ["名稱", "地區", "地位"],
                    "製程節點": ["節點", "EUV/DUV", "良率"],
                    "產能": ["月產能（K 片）", "稼動率"],
                    "投資": ["金額", "用途"],
                    "產品": ["類型", "代工/自製"]
                }
            },
            "能源": {
                "fields": ["時間", "能源類型", "裝置容量", "發電量", "電網", "政策"],
                "attributes": {
                    "時間": ["類型", "期間"],
                    "能源類型": ["太陽能", "風電", "核能", "火電", "儲能"],
                    "裝置容量": ["MW", "年增"],
                    "發電量": ["MWh", "自用/併網"],
                    "電網": ["投資", "升級範圍"],
                    "政策": ["電價", "補貼", "可再生比重"]
                }
            },
            "科技": {
                "fields": ["時間", "組織", "人物", "產品", "技術", "投資"],
                "attributes": {
                    "時間": ["類型", "階段", "里程碑"],
                    "組織": ["類型", "產業", "規模"],
                    "人物": ["職位", "專業", "角色"],
                    "產品": ["類型", "功能", "市場"],
                    "技術": ["領域", "創新點", "應用"],
                    "投資": ["金額", "用途", "來源"]
                }
            },
            "娛樂": {
                "fields": ["時間", "人物", "地點", "事件", "作品", "獎項"],
                "attributes": {
                    "時間": ["類型", "事件", "階段"],
                    "人物": ["身份", "榮譽", "角色"],
                    "地點": ["類型", "國家", "意義"],
                    "事件": ["類型", "性質", "規模"],
                    "作品": ["類型", "狀態", "題材"],
                    "獎項": ["名稱", "級別", "意義"]
                }
            },
            "體育": {
                "fields": ["時間", "人物", "賽事", "項目", "結果", "成就"],
                "attributes": {
                    "時間": ["類型", "賽事", "階段"],
                    "人物": ["身份", "國籍", "專項"],
                    "賽事": ["類型", "級別", "地點"],
                    "項目": ["類型", "輪次", "組別"],
                    "結果": ["比賽結果", "方式", "數據"],
                    "成就": ["類型", "項目", "意義"]
                }
            },
            "健康": {
                "fields": ["時間", "組織", "地點", "醫療", "方式", "對象"],
                "attributes": {
                    "時間": ["類型", "性質", "階段"],
                    "組織": ["類型", "職能", "層級"],
                    "地點": ["類型", "角色", "範圍"],
                    "醫療": ["類型", "疾病", "效果"],
                    "方式": ["性質", "範圍", "條件"],
                    "對象": ["類型", "標準", "數量"]
                }
            },
            "社會": {
                "fields": ["時間", "地點", "事件", "組織", "數量", "結果"],
                "attributes": {
                    "時間": ["類型", "性質", "緊急性"],
                    "地點": ["類型", "層級", "影響範圍"],
                    "事件": ["類型", "嚴重性", "原因"],
                    "組織": ["類型", "角色", "職責"],
                    "數量": ["對象", "性質", "規模"],
                    "結果": ["狀況", "性質", "後續"]
                }
            },
            "國際": {
                "fields": ["時間", "人物", "地點", "事件", "議題", "影響"],
                "attributes": {
                    "時間": ["類型", "性質", "重要性"],
                    "人物": ["職位", "角色", "國籍"],
                    "地點": ["類型", "國家", "戰略意義"],
                    "事件": ["類型", "性質", "層級"],
                    "議題": ["領域", "範圍", "重要性"],
                    "影響": ["範圍", "程度", "後續"]
                }
            }
        }
    
    def extract_by_category(self, text: str, category: str) -> Dict[str, Any]:
        """根據分類提取信息"""
        try:
            template = self.extraction_templates.get(category, self.extraction_templates["政治"])
            
            # 構建提取提示詞
            prompt = self._build_extraction_prompt(text, category, template)
            
            # 調用Ollama進行提取
            response = self._call_ollama(prompt)
            
            # 解析結果
            extracted_info = self._parse_extraction_result(response, template)
            
            return {
                "success": True,
                "category": category,
                "extracted_info": extracted_info,
                "original_text": text
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "category": category,
                "original_text": text
            }
    
    def _build_extraction_prompt(self, text: str, category: str, template: Dict) -> str:
        """構建提取提示詞"""
        fields_desc = ", ".join(template["fields"])
        
        prompt = f"""
請從以下{category}類新聞文本中提取結構化信息：

文本: "{text}"

請提取以下類型的信息: {fields_desc}

對於每個提取的信息，請提供相關屬性。

輸出格式要求：
1. 使用JSON格式
2. 每個提取項目包含"內容"和"屬性"
3. 屬性要具體且有意義

範例格式：
{{
    "時間": {{
        "內容": "2024年3月10日",
        "屬性": {{"類型": "具體日期", "場合": "質詢"}}
    }},
    "人物": {{
        "內容": "陳建仁",
        "屬性": {{"職位": "行政院長", "角色": "政策宣布者"}}
    }}
}}

請開始提取：
"""
        return prompt
    
    def _call_ollama(self, prompt: str) -> str:
        """調用Ollama API"""
        try:
            url = f"{settings.ollama_host}/api/generate"
            data = {
                "model": settings.default_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "top_p": 0.9
                }
            }
            
            response = requests.post(url, json=data, timeout=settings.ollama_timeout)
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "")
            
        except Exception as e:
            raise Exception(f"Ollama API調用失敗: {str(e)}")
    
    def _parse_extraction_result(self, response: str, template: Dict) -> Dict[str, Any]:
        """解析提取結果"""
        try:
            # 嘗試解析JSON
            if "{" in response and "}" in response:
                start = response.find("{")
                end = response.rfind("}") + 1
                json_str = response[start:end]
                
                extracted = json.loads(json_str)
                
                # 驗證和清理結果
                cleaned_result = {}
                for field in template["fields"]:
                    if field in extracted:
                        cleaned_result[field] = extracted[field]
                
                return cleaned_result
            else:
                # 如果不是JSON格式，嘗試解析文本
                return self._parse_text_result(response, template)
                
        except json.JSONDecodeError:
            # JSON解析失敗，嘗試文本解析
            return self._parse_text_result(response, template)
    
    def _parse_text_result(self, response: str, template: Dict) -> Dict[str, Any]:
        """解析文本格式的結果"""
        result = {}
        lines = response.split('\n')
        
        for line in lines:
            line = line.strip()
            if ':' in line:
                for field in template["fields"]:
                    if line.startswith(field):
                        content = line.split(':', 1)[1].strip()
                        result[field] = {
                            "內容": content,
                            "屬性": {}
                        }
                        break
        
        return result
    
    def get_supported_categories(self) -> List[str]:
        """獲取支持的分類列表"""
        return list(self.extraction_templates.keys())
    
    def get_category_fields(self, category: str) -> Dict[str, List[str]]:
        """獲取分類的提取欄位"""
        template = self.extraction_templates.get(category, {})
        return {
            "fields": template.get("fields", []),
            "attributes": template.get("attributes", {})
        }


# 全局實例
category_extractor = CategoryExtractor()


def extract_category_info(text: str, category: str) -> Dict[str, Any]:
    """提取分類信息的便捷函數"""
    return category_extractor.extract_by_category(text, category)


def get_extraction_template(category: str) -> Dict[str, Any]:
    """獲取提取模板"""
    return category_extractor.get_category_fields(category)


if __name__ == "__main__":
    # 測試用例
    test_cases = [
        {
            "text": "行政院長陳建仁於2024年3月10日在立法院接受質詢時表示，政府將推動數位轉型政策，預計投入500億元預算。",
            "category": "政治"
        },
        {
            "text": "台積電公布2024年第一季財報，營收達189.2億美元，年增16.9%，董事長劉德音表示AI需求強勁。",
            "category": "財經"
        }
    ]
    
    for case in test_cases:
        print(f"\n測試 {case['category']} 類提取:")
        print(f"文本: {case['text']}")
        result = extract_category_info(case['text'], case['category'])
        print(f"結果: {json.dumps(result, ensure_ascii=False, indent=2)}")