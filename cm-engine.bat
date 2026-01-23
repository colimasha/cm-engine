@echo off
REM Windows Command Prompt helper to use CM-Engine
REM This sets up the environment and lets you use 'cm-engine' commands

REM Get the project directory
cd /d "%~dp0"

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Run cm-engine with arguments
.venv\Scripts\cm-engine.exe %*
