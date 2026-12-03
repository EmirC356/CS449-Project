@echo off
rem Calibrated AI Feedback demo: relay (server.py) + USB bridge + browser, one double-click.
rem Works on any Windows PC with Python 3.9+. No COM number needed: the bridge finds the ESP32 itself.
setlocal
cd /d "%~dp0"
title Calibrated demo launcher

set "PY="
py -3 -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1 && set "PY=python"
if not defined PY goto :nopython
echo Python: %PY%

%PY% -c "import websockets.asyncio.server, serial.tools.list_ports" >nul 2>&1 && goto :start
echo Installing the Python packages websockets and pyserial (needs internet)...
%PY% -m pip install --user "websockets>=13" pyserial
%PY% -c "import websockets.asyncio.server, serial.tools.list_ports" >nul 2>&1 || goto :nopackages

:start
start "Relay - server.py" cmd /k %PY% server.py
ping -n 3 127.0.0.1 >nul
start "USB bridge - serial_bridge.py" cmd /k %PY% serial_bridge.py
ping -n 2 127.0.0.1 >nul
start "" http://localhost:8765/
echo.
echo Started. Keep the two new windows open during the demo:
echo   Relay      - the app server, http://localhost:8765/
echo   USB bridge - shows which COM port the ESP32 is on; unplugging and replugging is fine.
echo No Ollama on this PC? In Free demo, task T1 shows pre-written help.
ping -n 9 127.0.0.1 >nul
exit /b 0

:nopython
echo Python 3.9 or newer was not found.
echo Install it from https://www.python.org/downloads/ (tick "Add python.exe to PATH"), then run this file again.
pause
exit /b 1

:nopackages
echo Could not install websockets / pyserial. Check the internet connection and run this file again.
pause
exit /b 1
