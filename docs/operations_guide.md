# LangExtract 運維與管理指南（Operations Guide）

本文件面向運維/管理者，提供在生產或準生產環境中部署、監控、維護 LangExtract 新聞分析 API 的最佳實踐與排錯建議。

目標讀者：
- 需要在伺服器長期運行本服務的 SRE/DevOps/IT 管理人員
- 需要管理 LLM/Ollama 資源與 API 配置的工程師

---

## 1. 架構總覽與關鍵元件

- FastAPI 應用（api/app）
  - 路由：/api/v1/*（健康、分類、分析、智能提取等）
  - 依賴：pydantic、uvicorn、requests
- LLM 後端（Ollama）
  - 透過 settings.ollama_host 調用 /api/generate
  - 預設模型 DEFAULT_MODEL（可覆蓋）
- 一鍵腳本
  - oneclick.sh（macOS/Linux）
  - oneclick.bat（Windows）
- 設定管理：環境變數與 .env（優先順序：專案根目錄 .env → api/.env → 系統環境）

---

## 2. 安裝與部署

### 2.1 最小安裝（單機）
- 前置：Python 3.11+，建議本機或同網段上有可用 Ollama 服務。
- macOS/Linux：
```
cd LAB/langextract
chmod +x oneclick.sh
./oneclick.sh --daemon
```
- Windows：
```
cd LAB\langextract
oneclick.bat --daemon
```
- 驗證：
```
curl http://localhost:8085/api/v1/ping
curl http://localhost:8085/api/v1/health
```

### 2.2 參數與固定配置
- 預設固定（可覆蓋）：
  - OLLAMA_HOST=http://10.227.135.98:11434
  - DEFAULT_MODEL=gpt-oss:20b
- 覆蓋方式：
  - oneclick.sh:
    - ./oneclick.sh --ollama-host http://localhost:11434 --model gemma3:27b --port 8090
  - oneclick.bat:
    - oneclick.bat --ollama-host http://localhost:11434 --model gemma3:27b --port 8090
- .env（可選）：
  - 專案根目錄建立 .env 檔，內容如：
```
HOST=0.0.0.0
PORT=8085
OLLAMA_HOST=http://localhost:11434
DEFAULT_MODEL=gemma3:27b
LOG_LEVEL=INFO
```

### 2.3 推薦的生產部署選項
- Systemd 服務（Linux）
  - 以 oneclick.sh 為核心，寫成 systemd service，服務崩潰自啟。
- 反向代理與 TLS
  - Nginx/Caddy 前置，TLS 終結，轉發至 8085。
- 監控與告警
  - 指標：請求量、錯誤率、平均延時、LLM 超時率；
  - 日誌：uvicorn 日誌、API 結構化錯誤、Ollama 調用錯誤統計。

---

## 3. 配置參數說明

設定位置：api/config/settings.py

- host（HOST）：預設 0.0.0.0
- port（PORT）：預設 8085
- ollama_host（OLLAMA_HOST）：Ollama API 服務位址
- default_model（DEFAULT_MODEL）：預設模型
- ollama_timeout：Ollama 超時（秒），預設 300
- log_level（LOG_LEVEL）：INFO/DEBUG/ERROR
- cors_origins（CORS_ORIGINS）：預設 *

變更方式：
- oneclick（最簡單）：傳入參數或事先 export 環境變數
- .env：於專案根目錄設定
- 原始碼：直接修改 settings.py（不建議）

---

## 4. 運行與維護

### 4.1 啟動/停止/重啟
- macOS/Linux：
```
./oneclick.sh            # 前景
./oneclick.sh --daemon   # 背景
./oneclick.sh stop       # 停止背景
./oneclick.sh status     # 背景狀態
./oneclick.sh logs       # 追蹤日誌
```
- Windows：
```
oneclick.bat            
oneclick.bat --daemon   
oneclick.bat stop       
oneclick.bat status     
oneclick.bat logs
```

### 4.2 健康檢查與回應時間
- /api/v1/ping：單純 API 存活
- /api/v1/health：包含 Ollama 健康（/api/tags）
- 高延時/超時處理：
  - LLM 端點（/smart-extract, /analyze）若遇 300 秒超時，考慮：
    - 暫用較輕模型（gemma2:2b）
    - 降溫度 / 降生成長度
    - force_category（讓提示更聚焦）
    - 延長 OLLAMA_TIMEOUT（settings 或環境變數）

### 4.3 日誌位置
- 一鍵背景模式：
  - .oneclick_api.log（於專案根目錄）
- API 內部錯誤：統一 JSON 格式返回 error.code/message/path/timestamp
- 建議導入到 ELK/Cloud Logging 以便檢索與告警

---

## 5. 安全與權限
- 對外服務建議加 API Gateway 或 WAF；
- 若開放公網，請配置 CORS 白名單與基本身份驗證（可在 FastAPI 中間件擴充）；
- 避免將管理端點暴露至公網（如 /status 之類調試路徑）。

---

## 6. 監控與可觀測性
- 指標：
  - 每分鐘請求數（QPM）、HTTP 狀態碼分佈、平均/分位延時
  - LLM 調用成功率/超時率（按模型分組）
- 建議整合：
  - Prometheus + Grafana（自建）
  - 或雲端監控（GCP Cloud Monitoring / AWS CloudWatch）

---

## 7. 常見問題與排錯

### Q1: /health 顯示 Ollama unhealthy
- 檢查 OLLAMA_HOST 是否可達（curl $OLLAMA_HOST/api/tags）
- 檢查模型是否已 pull 並可用（ollama pull <model>）
- 檢查 settings.ollama_timeout 是否過短

### Q2: /smart-extract 或 /analyze 500 並提示 Read timed out
- 長文 + 大模型 = 需要更長超時或更聚焦提示；
- 採用 gemma2:2b/7b 暫時取得結果；
- 將 OLLAMA_TIMEOUT 調至 600 秒再試；
- 減少輸出欄位或採簡化模式（extract_mode=simple）。

### Q3: 分類不如預期（例如偏向政治）
- 啟用 hybrid 策略（規則 + LLM 建議關鍵詞）
- 使用 force_category 指向更符合語意的模板（汽車/財經）
- 自訂關鍵詞：補強類別詞庫（可透過 PR 調整 news_classifier.py）

### Q4: 內存/CPU 壓力高
- 降低並發（Nginx/反向代理限制）
- 將智能提取（/smart-extract）與全面分析（/analyze）分流部署
- 使用更輕量模型或將大模型移到高配主機

---

## 8. 版本管理與升級
- 以 Git 管理，使用分支與 PR 流程；
- 升級前先在測試環境驗證 LLM 回應品質；
- 對外暴露的 API 保持版本前綴（/api/v1/），新增功能避免破壞性變更。

---

## 9. 災難恢復（DR）
- 程式碼與 .env 檔定期備份；
- 監控連通性：一旦 Ollama 不可用，降級為規則分類功能；
- 預備替代模型與備援主機（多個 OLLAMA_HOST）；

---

## 10. 安全審計與合規
- 日誌中避免輸出敏感個資；
- 若有上游數據授權限制，需遵守使用條款；
- 定期更新依賴、修補 CVE。

---

## 11. 混合分類（規則+LLM）開關與監控

混合分類目標：在保留規則分類低延時與可控性的前提下，利用 LLM 提供的「動態建議關鍵詞」強化分類準確度。

### 11.1 架構與資料流
- 規則分類（Rule）先行，取 Top-K 類別（預設 K=3）
- LLM 對 Top-K 類別進行關鍵詞建議（present、weight、evidence）
- 加權融合：WeightedScore = α·RuleScore + β·Σ(weight·present)
- 取最大加權分數作為最終類別

建議：α=0.6、β=0.4 作為初始值，依觀測調整。

### 11.2 啟用與配置
- 介面層開關（範例）：
  - /api/v1/classify?mode=hybrid 或 /api/v1/analyze?mode=hybrid
  - 若未指定 mode，預設 rule-only（行為不變）
- 服務層開關（設定建議）：
  - HYBRID_ENABLED=true/false（環境變數或 settings 增補）
  - HYBRID_TOPK=3（Top-K 個類別做 LLM 關鍵詞建議）
  - HYBRID_ALPHA=0.6、HYBRID_BETA=0.4（權重）
  - HYBRID_TIMEOUT=（單次 LLM 關鍵詞建議 call timeout）

### 11.3 監控指標（Metrics）
建議將以下指標導出到監控系統：
- hybrid.enabled（gauge）：1/0
- hybrid.requests_total（counter）：混合分類請求數
- hybrid.failures_total（counter）：混合分類失敗數（包含 LLM 逾時）
- hybrid.llm_latency_seconds（histogram）：單次建議關鍵詞 LLM latency
- hybrid.llm_timeout_total（counter）：LLM 逾時次數
- hybrid.delta_category_change_total（counter）：混合模式使類別發生變更的次數（與 rule-only 比較）
- hybrid.delta_confidence_mean（gauge）：混合模式相對於 rule-only 的平均信心增益
- hybrid.keyword_present_ratio（gauge）：建議關鍵詞 present=true 的比例

### 11.4 日誌與抽樣
- 對於發生「類別變更」的案例（rule-only ≠ hybrid），建議抽樣記錄：
  - 原文 hash、rule-only 類別/分數、hybrid 類別/分數、建議關鍵詞（term、present、weight）
  - 便於後續行為分析與迭代調整 α/β
- 對於 LLM 逾時/錯誤，建議記錄：
  - 類別、用時、錯誤碼/訊息、請求體積（字數）、模型/主機

### 11.5 故障切換（Fallback）
- LLM 不可用或逾時：回落到 rule-only；
- 若 hybrid.failures_total 增長異常，建議自動關閉混合模式（HYBRID_ENABLED=false），並告警。

### 11.6 成本與配額
- 混合分類會增加 LLM 調用次數（Top-K），建議：
  - 僅對需要更高準確度的場景或流量採樣啟用；
  - 對熱門類別維護少量 few-shot 提示，提高穩定度，減少重試；
  - 導入快取：以 (textHash + category) 做 10–30 分鐘快取，降低重複請求成本。

### 11.7 驗證與灰度
- 建立 A/B 測試：對比 rule-only 與 hybrid 的精度/誤差與用戶體驗；
- 灰度釋出：小流量開關 HYBRID_ENABLED=true，觀察指標穩定後逐步擴大；

---

## 12. 調整 Prompts（提示詞）

本系統將提示詞集中於 `api/prompts/` 目錄，避免硬編碼：
- `dynamic_keywords.yaml`：動態關鍵詞抽取提示詞與 schema 範例
- `analyze_prompt.yaml`：全面分析（analyze）模板（instructions/preamble/structure/closing）

### 12.1 修改方式
1) 編輯對應 YAML 檔（建議小步調整）：
```
api/prompts/dynamic_keywords.yaml
api/prompts/analyze_prompt.yaml
```
2) 重新載入：
- 呼叫管理端點（無需重啟）：
```
curl -X POST http://localhost:8085/api/v1/admin/reload-prompts
```
- 或重啟 API 服務：
```
./oneclick.sh stop && ./oneclick.sh --daemon
```

### 12.2 最佳實踐
- 保持輸出 JSON 結構穩定；測試大綱變更是否影響解析。
- 對「短詞」與「複合詞化約」規則，建議優先透過提示詞約束，再以程式後處理作保險。
- 分環境管理：可考慮 dev/prod 兩份 YAML，搭配環境變數切換。

---

## 13. 附錄：運維常用指令

- 前景啟動：
```
uvicorn --app-dir api app.main:app --host 0.0.0.0 --port 8085
```
- 背景啟動（oneclick.sh）：
```
./oneclick.sh --daemon
./oneclick.sh status
./oneclick.sh logs
./oneclick.sh stop
```
- 健康檢查：
```
curl -s http://localhost:8085/api/v1/health | jq
```
- LLМ 直連測試：
```
curl -s "$OLLAMA_HOST/api/tags" | jq
```

---

如需擴充/調整本指南，請提交 PR 或告訴我你希望新增的章節。