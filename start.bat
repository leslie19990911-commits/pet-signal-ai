@echo off
cd /d "%~dp0"
echo Starting PetSignal local MVP...
echo.
echo Open this URL in your browser:
echo http://127.0.0.1:8765
echo.
echo AI key is optional. To use an AI API, edit this file and set:
echo   PET_SIGNAL_AI_API_KEY
echo   PET_SIGNAL_AI_ENDPOINT
echo   PET_SIGNAL_AI_MODEL
echo.
REM Fill your key below if you want AI-generated reports instead of rule templates.
REM Example:
REM set PET_SIGNAL_AI_API_KEY=sk-66da47aead9d4a3f89d5d3ff6da7b16b
REM set PET_SIGNAL_AI_ENDPOINT=https://dashscope.aliyuncs.com/compatible-mode/v1
REM set PET_SIGNAL_AI_MODEL=deepseek-v4-flash
"C:\Users\11968\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" run_local.py
pause
