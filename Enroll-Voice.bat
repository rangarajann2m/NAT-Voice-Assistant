@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe goto missing
echo This will replace the existing local voice profile if one exists.
.venv\Scripts\python.exe speaker.py
pause
exit /b
:missing
echo Run Setup.bat first.
pause
