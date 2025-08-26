@echo off
REM LangExtract 一鍵啟動腳本（Windows）
REM 用法：
REM   1) 前景啟動（預設 8085）
REM      oneclick.bat
REM   2) 指定埠與 Ollama 位址（前景）
REM      oneclick.bat --port 8090 --ollama-host http://localhost:11434 --model gemma3:27b
REM   3) 背景模式啟動（寫入 .oneclick_api.pid 與 .oneclick_api.log）
REM      oneclick.bat --daemon
REM   4) 停止背景服務 / 狀態 / 觀察日誌
REM      oneclick.bat stop
REM      oneclick.bat status
REM      oneclick.bat logs

setlocal enabledelayedexpansion
set SCRIPT_DIR=%~dp0
set PROJECT_ROOT=%SCRIPT_DIR:~0,-1%
set VENV_DIR=%PROJECT_ROOT%\.venv
set PID_FILE=%PROJECT_ROOT%\.oneclick_api.pid
set LOG_FILE=%PROJECT_ROOT%\.oneclick_api.log

set HOST=0.0.0.0
set PORT=8085
REM 預設固定值（可透過參數或環境變數覆蓋）
if "%OLLAMA_HOST%"=="" (set OLLAMA_HOST_ENV=http://10.227.135.98:11434) else (set OLLAMA_HOST_ENV=%OLLAMA_HOST%)
if "%DEFAULT_MODEL%"=="" (set DEFAULT_MODEL_ENV=gpt-oss:20b) else (set DEFAULT_MODEL_ENV=%DEFAULT_MODEL%)
set CMD=start
set DAEMON=false

:parse_args
if "%~1"=="" goto after_args
if /I "%~1"=="stop" (set CMD=stop& shift & goto parse_args)
if /I "%~1"=="status" (set CMD=status& shift & goto parse_args)
if /I "%~1"=="logs" (set CMD=logs& shift & goto parse_args)
if /I "%~1"=="--port" (set PORT=%~2& shift & shift & goto parse_args)
if /I "%~1"=="--host" (set HOST=%~2& shift & shift & goto parse_args)
if /I "%~1"=="--ollama-host" (set OLLAMA_HOST_ENV=%~2& shift & shift & goto parse_args)
if /I "%~1"=="--model" (set DEFAULT_MODEL_ENV=%~2& shift & shift & goto parse_args)
if /I "%~1"=="--daemon" (set DAEMON=true& shift & goto parse_args)
echo 未知參數: %~1
exit /b 1
:after_args

REM 選擇 Python
set PY_EXE=
where py >nul 2>nul && set PY_EXE=py -3.11
if "%PY_EXE%"=="" (where py >nul 2>nul && set PY_EXE=py -3)
if "%PY_EXE%"=="" (where python >nul 2>nul && set PY_EXE=python)
if "%PY_EXE%"=="" (
  echo 無法找到 Python，請安裝 Python 3.11+。
  exit /b 1
)

REM 建立並啟用 venv
if not exist "%VENV_DIR%" (
  echo [INFO] 建立虛擬環境: %VENV_DIR%
  %PY_EXE% -m venv "%VENV_DIR%"
)
call "%VENV_DIR%\Scripts\activate.bat"
python -V
pip -V

echo [INFO] 安裝依賴（若已安裝則跳過）
pip install --upgrade pip setuptools wheel
pip install -r "%PROJECT_ROOT%\api\requirements.txt"

if /I "%CMD%"=="stop" goto do_stop
if /I "%CMD%"=="status" goto do_status
if /I "%CMD%"=="logs" goto do_logs

REM 啟動
set OLLAMA_HOST=%OLLAMA_HOST_ENV%
set DEFAULT_MODEL=%DEFAULT_MODEL_ENV%
if /I "%DAEMON%"=="true" (
  echo [INFO] 以背景模式啟動 API，PID: %PID_FILE%  LOG: %LOG_FILE%
  powershell -NoProfile -Command ^
    "Start-Process -FilePath 'uvicorn' ^
      -ArgumentList '--app-dir','api','app.main:app','--host','%HOST%','--port','%PORT%','--log-level','info' ^
      -WorkingDirectory '%PROJECT_ROOT%' ^
      -RedirectStandardOutput '%LOG_FILE%' -RedirectStandardError '%LOG_FILE%' -PassThru ^|
      Select-Object -ExpandProperty Id ^| Out-File -Encoding ascii '%PID_FILE%'"
  timeout /t 2 >nul
  goto do_status
) else (
  echo [INFO] 以前景模式啟動 API（Ctrl + C 可停止）
  cd /d "%PROJECT_ROOT%"
  uvicorn --app-dir api app.main:app --host %HOST% --port %PORT%
  goto :eof
)

:do_stop
if exist "%PID_FILE%" (
  set /p PID=<"%PID_FILE%"
  for /f "tokens=*" %%A in ("%PID_FILE%") do set PID=%%~A
  if not "%PID%"=="" (
    echo [INFO] 停止 PID=%PID%
    taskkill /PID %PID% /F >nul 2>nul
  )
  del "%PID_FILE%" >nul 2>nul
  echo [OK] 已停止背景服務
) else (
  echo [WARN] 找不到 PID 文件，可能未以背景模式啟動
)
exit /b 0

:do_status
if exist "%PID_FILE%" (
  set /p PID=<"%PID_FILE%"
  for /f "tokens=*" %%A in ("%PID_FILE%") do set PID=%%~A
  if not "%PID%"=="" (
    tasklist /FI "PID eq %PID%" | find "%PID%" >nul 2>nul && (
      echo [OK] 服務運行中（PID=%PID%，PORT=%PORT%）
      echo     訪問 http://localhost:%PORT%/docs
    ) || (
      echo [INFO] 未偵測到背景服務（PID 檔案存在但程序已不在）
    )
  ) else (
    echo [INFO] 未偵測到背景服務（PID 檔案為空）
  )
) else (
  echo [INFO] 未偵測到背景服務
)
exit /b 0

:do_logs
if exist "%LOG_FILE%" (
  powershell -NoProfile -Command "Get-Content -Path '%LOG_FILE%' -Wait"
) else (
  echo [WARN] 尚無日誌文件：%LOG_FILE%
)
exit /b 0
