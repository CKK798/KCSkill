@echo off
setlocal
cd /d "%~dp0"
set "PYTHON_CMD="
py -3 --version >nul 2>nul && set "PYTHON_CMD=py -3"
if not defined PYTHON_CMD python --version >nul 2>nul && set "PYTHON_CMD=python"
if not defined PYTHON_CMD (
  echo Python 3.10 or later was not found. Install Python and try again.
  pause
  exit /b 1
)
%PYTHON_CMD% -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)"
if errorlevel 1 (
  echo KCSkill requires Python 3.10 or later.
  pause
  exit /b 1
)
%PYTHON_CMD% -m kcsskill.webapp
if errorlevel 1 pause
