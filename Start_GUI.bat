@echo off
cd /d "%~dp0"
set "PYW="
for /f "delims=" %%I in ('python -c "import sys, os; p=os.path.join(os.path.dirname(sys.executable), 'pythonw.exe'); print(p if os.path.exists(p) else sys.executable)"') do set "PYW=%%I"
if "%PYW%"=="" set "PYW=pythonw"
start "" "%PYW%" "%~dp0fpc_gui.py"
