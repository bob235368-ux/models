@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py -3 setup_archive.py) else (python setup_archive.py)
echo.
echo Setup exited with code %errorlevel%. See messages above.
pause
