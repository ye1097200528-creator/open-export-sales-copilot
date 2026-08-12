@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo Python 3.9 or newer is required.
  pause
  exit /b 1
)

if not exist ".venv" python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -e ".[demo]"
python -m streamlit run app.py

endlocal
