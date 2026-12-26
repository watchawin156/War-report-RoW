@echo off
chcp 65001 >nul
cd /d "%~dp0"
python watch_clipboard.py
pause
