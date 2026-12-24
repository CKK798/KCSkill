@echo off
setlocal
cd /d "%~dp0"
set "PYTHON_CMD="
py -3 --version >nul 2>nul && set "PYTHON_CMD=py -3"
if not defined PYTHON_CMD python --version >nul 2>nul && set "PYTHON_CMD=python"
if not defined PYTHON_CMD (
  echo Python 3.10 or later was not found.
  pause
  exit /b 1
)
if not exist .venv\Scripts\python.exe (
  %PYTHON_CMD% -m venv .venv
  if errorlevel 1 exit /b 1
)
set "PYTHON_CMD=.venv\Scripts\python.exe"
%PYTHON_CMD% -m pip install -r requirements-build.txt
if errorlevel 1 exit /b 1
%PYTHON_CMD% scripts\build_skill.py
if errorlevel 1 exit /b 1
%PYTHON_CMD% scripts\package_skill.py
if errorlevel 1 exit /b 1
%PYTHON_CMD% -m PyInstaller --clean --noconfirm --onefile --name KCSkill --paths . --add-data "web;web" scripts\run_app.py
if errorlevel 1 exit /b 1
%PYTHON_CMD% scripts\package_portable.py
if errorlevel 1 exit /b 1
%PYTHON_CMD% scripts\write_checksums.py
