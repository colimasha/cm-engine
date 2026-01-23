@echo off
REM CM-Engine Frontend Dashboard Launcher
REM This batch file runs the Streamlit dashboard

cd /d "%~dp0"

echo.
echo ╔════════════════════════════════════════╗
echo ║   CM-Engine Dashboard                  ║
echo ║   Starting Streamlit interface...      ║
echo ╚════════════════════════════════════════╝
echo.

REM Activate virtual environment and run streamlit
call .venv\Scripts\activate.bat
streamlit run frontend/app.py

REM If streamlit closes, show message
echo.
echo Dashboard closed. Press any key to exit...
pause
