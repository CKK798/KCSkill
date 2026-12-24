@echo off
setlocal
cd /d "%~dp0"
py -3 -m pip install -r requirements-build.txt
if errorlevel 1 exit /b 1
py -3 -m PyInstaller --clean --noconfirm --onefile --name KCSkill --paths . --add-data "web;web" scripts\run_app.py
