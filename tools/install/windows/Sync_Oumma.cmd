@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Sync_Oumma.ps1" %*
set "RESULT=%ERRORLEVEL%"
echo.
echo Rapport: %~dp0Sync_Oumma_report.txt
pause
exit /b %RESULT%
