# LangExtract 一頁快速安裝與啟動指南

5 分鐘內啟動新聞分析 API 服務。

你將得到：一個在 http://localhost:8085 提供 REST API 的服務，可做新聞分類與（可選）LLM 智能提取。

—

一、系統需求
- macOS / Linux / Windows
- Python 3.11+（macOS/Linux 內建或從 python.org 安裝）
- 可選：Ollama（若要使用「/analyze」或「/smart-extract」等 LLM 端點）

二、一鍵啟動（建議｜優先使用 oneclick.sh）
macOS / Linux：
```
cd LAB/langextract
chmod +x smart_start.sh setup_environment.sh activate_env.sh start_project.sh stop_project.sh || true
./smart_start.sh
```
Windows（PowerShell 或 cmd）：
```
cd LAB\langextract
smart_start.bat
```
啟動完成後，瀏覽器打開 http://localhost:8085/docs 應可看到 API 文件。

三、快速驗證
```
# 服務存活
curl http://localhost:8085/api/v1/ping

# 服務健康（會檢查 Ollama）
curl -i http://localhost:8085/api/v1/health
```
如果你沒有安裝/啟動 Ollama，/health 可能回 503（unhealthy），屬正常現象；服務仍可使用分類等不依賴 LLM 的端點。

四、常用端點（極簡）
- GET /api/v1/ping            → 快速存活檢查
- GET /api/v1/health          → 健康檢查（含 Ollama 狀態）
- POST /api/v1/classify       → 關鍵詞規則的新聞分類（不依賴 LLM）
- POST /api/v1/smart-extract  → 先分類再提取（依賴 LLM，建議搭配 Ollama）
- POST /api/v1/analyze        → 全面分析（依賴 LLM）
- GET  /docs                  → 互動式 API 文件

**`/smart-extract` vs `/analyze` 的選擇：**
- `/smart-extract`：**推薦日常使用**。它會先用高效率的規則分類器判斷新聞類別，再根據該類別進行針對性的資訊提取。速度較快，目的性強。
- `/analyze`：用於**深度分析**。它會直接對文本進行全面、詳細的結構化分析，不預先分類。功能最完整，但速度較慢，消耗資源較多。

五、最常用範例
1) 分類（不需要 LLM）：
```
curl -s -X POST http://localhost:8085/api/v1/classify \
  -H "Content-Type: application/json" \
  -d '{"text":"台積電公布財報，營收創新高"}'
```

2) 智能提取（推薦，需要 LLM）：
```
curl -s -X POST http://localhost:8085/api/v1/smart-extract \
  -H "Content-Type: application/json" \
  -d '{"text":"台積電公布財報，營收創新高"}'
```

3) 全面分析（需要本機或遠端 Ollama）：
用於**深度分析**。它會直接對文本進行全面、詳細的結構化分析，不預先分類。功能最完整，但速度較慢，消耗資源較多。
- 安裝並啟動 Ollama（https://ollama.com/）
- 預設模型可用 gemma3:27b 或你自己的模型
- 如在其他主機：設定 OLLAMA_HOST
```
# macOS/Linux 範例（臨時設定僅對當前終端有效）
export OLLAMA_HOST=http://localhost:11434
export DEFAULT_MODEL=gemma3:27b

curl -s -X POST http://localhost:8085/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"text":"行政院長表示將推動數位轉型，預計投入500億元。","model":"gemma3:27b","temperature":0.2,"extract_mode":"comprehensive"}'
```

六、開發者：手動安裝與啟動

如果你想手動管理環境或進行開發，請遵循以下步驟。

**1. 建立並啟用虛擬環境（擇一）**

*   **使用 `conda` (推薦):**
    ```bash
    # 建立 conda 環境
    conda create -n langextract python=3.11 -y
    
    # 啟用環境
    conda activate langextract
    ```

*   **使用 `venv`:**
    ```bash
    # 建立 venv 環境 (macOS/Linux)
    python3.11 -m venv .venv
    source .venv/bin/activate
    
    # 建立 venv 環境 (Windows)
    py -3.11 -m venv .venv
    .\.venv\Scripts\activate
    ```

**2. 安裝依賴套件**
```bash
# 確保 pip 是最新版本
pip install --upgrade pip

# 安裝專案所需套件
pip install -r requirements.txt
```

**3. 啟動 API 服務**
```bash
# 從專案根目錄執行
uvicorn app.main:app --app-dir api --host 0.0.0.0 --port 8085 --reload
```

七、停止服務
- 使用腳本：
```
./stop_project.sh
```
- 或在前景模式下：Ctrl + C

八、常見問題
- 權限被拒（Permission denied）
  - 對腳本加執行權限：`chmod +x *.sh`
- 端口被占用（Port already in use）
  - 改用其他端口：
    - 腳本：`bash api/start_api.sh --port 8090`
    - 手動：`uvicorn --app-dir api app.main:app --port 8090`
- /health 顯示 Ollama unhealthy
  - 安裝並啟動 Ollama：`ollama serve`
  - 設定 OLLAMA_HOST，如 `http://localhost:11434`

九、環境變數（必要時）
- OLLAMA_HOST：Ollama 位址（預設 http://localhost:11434）
- DEFAULT_MODEL：預設 LLM 模型（如 gemma3:27b）
- HOST、PORT：服務位址與端口（預設 0.0.0.0:8085）
- 可在專案根目錄建立 .env 檔（已有範例 .env.example）

—
恭喜！現在你已能啟動與使用 LangExtract 新聞分析 API。如果需要我幫你一鍵驗證幾個端點或設定 OLLAMA_HOST，告訴我你的環境（是否已安裝 Ollama、想用的模型）。