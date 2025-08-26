@echo off
setlocal

set BASE_DIR=%~dp0
cd /d "%BASE_DIR%"

REM Optional: set RUN_ANALYZE=1 to include /analyze integration test
if /i "%1"=="--with-analyze" (
  set RUN_ANALYZE=1
)

pytest -q

endlocal
