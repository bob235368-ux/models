@echo off
setlocal
cd /d "%~dp0"
echo Portable AI archive setup
echo =========================
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.9+ from https://www.python.org/downloads/windows/
  echo During installation, enable "Add python.exe to PATH".
  pause
  exit /b 1
)
python --version
python -u setup_archive.py
set "RESULT=%ERRORLEVEL%"
echo.
if "%RESULT%"=="0" (
  echo Setup completed successfully.
) else (
  echo Setup failed with exit code %RESULT%. Read the error and traceback above.
)
pause
exit /b %RESULT%
