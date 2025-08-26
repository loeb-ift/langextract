# 關鍵詞正規化（化約）維護指南

本指南說明如何維護與調整「關鍵詞抽取與核心化約」流程，確保 suggested_keywords 輸出為 1–4 字、常用且可用的短詞。

## 1. 架構概覽
- dynamic_keywords：從文章抽取候選關鍵詞（LLM）
  - 提示詞：api/prompts/dynamic_keywords.yaml
- keyword_normalizer：將候選詞正規化為 1–4 字核心詞（LLM one-shot）
  - 提示詞：api/prompts/normalize_keyword.yaml
- analyze：主體分析提示詞（結構輸出）
  - 提示詞：api/prompts/analyze_prompt.yaml
- 即時重載：/api/v1/admin/reload-prompts（清除 analyze 快取；dynamic/normalize 讀檔即生效）

## 2. 調整提示詞
- 編輯 YAML：
  - api/prompts/dynamic_keywords.yaml（抽取規則/JSON範例）
  - api/prompts/normalize_keyword.yaml（化約規則/one-shot範例/輸出 schema）
  - api/prompts/analyze_prompt.yaml（分析模板）
- 重載方式：
  - dynamic/normalize：每次請求讀檔（熱更新）
  - analyze：curl -X POST http://localhost:8085/api/v1/admin/reload-prompts

## 3. 本地驗證 present
- 程式會對 normalized 做字面匹配（normalized in 原文 text），若未命中，present 會標記為 false。
- 目的：避免 LLM 誤判 present，且便於下游使用者篩選。

## 4. 批次化 normalize
- keyword_normalizer.normalize_terms_via_llm 已支援傳入多個 terms，一次性發送可降低延時與成本。
- 後續可在 dynamic_keywords 層做聚合，再批次呼叫正規化。

## 5. 推薦質量檢查
- 針對新類別/新提示變更，請用 10–20 條新聞標題（或段落）驗證：
  - 產出短詞是否為 1–4 字
  - present 是否能字面命中原文
  - 是否出現泛詞（例如：新聞、今天、事件）
  - 是否出現長片語（若有，調整 normalize_keyword.yaml）

## 6. 常見錯誤與處理
- LLM 超時：降低溫度、縮短輸出、或切換較輕模型；也可延長 settings.ollama_timeout。
- JSON 解析錯誤：確認 YAML 的 schema 範例是否正確；避免多餘文字或註解出現在模型輸出中。
- present 全為 false：確認文本語言/字形一致；若使用繁簡混合，建議加入同義詞映射或轉換。

## 7. 版本/環境建議
- 建議將 prompts/ 目錄納入版本管控並做變更審查；
- 可為 dev/prod 維護兩份 YAML，透過環境變數或配置切換；
- 大改前先在測試環境以 /smart-extract、/analyze 做 A/B 對比。

---
如需我幫你批次測試或導入快取策略，請告訴我你的場景與模型資源。