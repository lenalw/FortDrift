@echo off
rem Go to the folder of this script, so it works from anywhere
cd /d "%~dp0"

py -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py

rem Keep the window open to read errors
pause
