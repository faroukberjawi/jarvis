@echo off
REM Double-click to start Jarvis.
cd /d "%~dp0"
".venv\Scripts\python.exe" -m jarvis.main
pause
