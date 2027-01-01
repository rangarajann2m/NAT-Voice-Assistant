@echo off
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto install
py -3.11 -m venv .venv
if errorlevel 1 goto failed
:install
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install --only-binary=webrtcvad-wheels -r requirements.txt
if errorlevel 1 goto failed
rem Resemblyzer requests webrtcvad, whose Windows source build needs C++.
rem Its runtime dependencies are installed above with the wheel distribution.
.venv\Scripts\python.exe -m pip install --no-deps resemblyzer==0.1.4
if errorlevel 1 goto failed
.venv\Scripts\python.exe -c "from resemblyzer import VoiceEncoder, preprocess_wav; import webrtcvad, sounddevice, playwright; print('Imports OK')"
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m playwright install chromium
if errorlevel 1 goto failed
echo Setup complete. Run Enroll-Voice.bat next.
pause
exit /b 0
:failed
echo Setup failed. Check the error above and confirm Python 3.11 is installed.
pause
exit /b 1
