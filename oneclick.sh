#!/usr/bin/env bash
# LangExtract 一鍵啟動腳本（最小化）
# 用法：
#  1) 前景啟動（預設 8085）
#     ./oneclick.sh
#  2) 指定埠與 Ollama 位址（前景）
#     ./oneclick.sh --port 8090 --ollama-host http://localhost:11434 --model gemma3:27b
#  3) 以背景模式啟動（寫入 .oneclick_api.pid 與 .oneclick_api.log）
#     ./oneclick.sh --daemon
#  4) 停止背景服務
#     ./oneclick.sh stop
#  5) 查看狀態 / 日誌
#     ./oneclick.sh status
#     ./oneclick.sh logs

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR"
VENV_DIR="$PROJECT_ROOT/.venv"
PID_FILE="$PROJECT_ROOT/.oneclick_api.pid"
LOG_FILE="$PROJECT_ROOT/.oneclick_api.log"

HOST="0.0.0.0"
PORT="8085"
# 預設固定值（可透過參數或環境變數覆蓋）
OLLAMA_HOST_ENV="${OLLAMA_HOST:-http://10.227.135.98:11434}"
DEFAULT_MODEL_ENV="${DEFAULT_MODEL:-gpt-oss:20b}"
DAEMON=false
CMD="start"

# 解析參數
while [[ $# -gt 0 ]]; do
  case "$1" in
    stop|status|logs)
      CMD="$1"; shift ;;
    --port)
      PORT="$2"; shift 2 ;;
    --host)
      HOST="$2"; shift 2 ;;
    --ollama-host)
      OLLAMA_HOST_ENV="$2"; shift 2 ;;
    --model)
      DEFAULT_MODEL_ENV="$2"; shift 2 ;;
    --daemon)
      DAEMON=true; shift ;;
    *) echo "未知參數: $1"; exit 1 ;;
  esac
done

choose_python() {
  for cmd in python3.12 python3.11 python3.10 python3 python; do
    if command -v "$cmd" >/dev/null 2>&1; then
      echo "$cmd"; return 0
    fi
  done
  echo ""; return 1
}

ensure_venv() {
  local py
  py="$(choose_python)" || { echo "找不到 Python，請安裝 Python 3.11+"; exit 1; }
  if [[ ! -d "$VENV_DIR" ]]; then
    echo "[INFO] 建立虛擬環境：$VENV_DIR"
    "$py" -m venv "$VENV_DIR"
  fi
  # shellcheck disable=SC1091
  source "$VENV_DIR/bin/activate"
  python -V
  pip -V
  echo "[INFO] 安裝依賴（若已安裝則跳過）"
  pip install --upgrade pip setuptools wheel >/dev/null
  pip install -r "$PROJECT_ROOT/api/requirements.txt"
}

start_fg() {
  echo "[INFO] 以前景模式啟動 API 服務（Ctrl + C 可停止）"
  export OLLAMA_HOST="$OLLAMA_HOST_ENV"
  export DEFAULT_MODEL="$DEFAULT_MODEL_ENV"
  exec uvicorn --app-dir "$PROJECT_ROOT/api" app.main:app --host "$HOST" --port "$PORT"
}

start_bg() {
  echo "[INFO] 以背景模式啟動 API 服務，PID: $PID_FILE，LOG: $LOG_FILE"
  export OLLAMA_HOST="$OLLAMA_HOST_ENV"
  export DEFAULT_MODEL="$DEFAULT_MODEL_ENV"
  nohup uvicorn --app-dir "$PROJECT_ROOT/api" app.main:app \
    --host "$HOST" --port "$PORT" --log-level info \
    > "$LOG_FILE" 2>&1 & echo $! > "$PID_FILE"
  sleep 2
  if ps -p "$(cat "$PID_FILE" 2>/dev/null)" >/dev/null 2>&1; then
    echo "[OK] 服務已啟動：http://localhost:$PORT/docs"
  else
    echo "[ERR] 啟動失敗，請查看日誌：$LOG_FILE"; exit 1
  fi
}

stop_bg() {
  if [[ -f "$PID_FILE" ]]; then
    local pid
    pid="$(cat "$PID_FILE")"
    if ps -p "$pid" >/dev/null 2>&1; then
      echo "[INFO] 停止 PID=$pid"
      kill "$pid" || true
    fi
    rm -f "$PID_FILE"
    echo "[OK] 已停止背景服務"
  else
    echo "[WARN] 找不到 PID 文件，可能未以背景模式啟動"
  fi
}

status_bg() {
  if [[ -f "$PID_FILE" ]] && ps -p "$(cat "$PID_FILE")" >/dev/null 2>&1; then
    echo "[OK] 服務運行中（PID=$(cat "$PID_FILE")，PORT=$PORT）"
  else
    echo "[INFO] 未偵測到背景服務"
  fi
}

logs_tail() {
  if [[ -f "$LOG_FILE" ]]; then
    tail -n 100 -f "$LOG_FILE"
  else
    echo "[WARN] 尚無日誌文件：$LOG_FILE"
  fi
}

main() {
  case "$CMD" in
    stop) stop_bg ;;
    status) status_bg ;;
    logs) logs_tail ;;
    start)
      ensure_venv
      if [[ "$DAEMON" == true ]]; then
        start_bg
      else
        start_fg
      fi
      ;;
  esac
}

main "$@"
