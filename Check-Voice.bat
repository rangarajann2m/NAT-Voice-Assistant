@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe goto missing
.venv\Scripts\python.exe check_voice.py
pause
exit /b
:missing
echo Run Setup.bat first.
pause
