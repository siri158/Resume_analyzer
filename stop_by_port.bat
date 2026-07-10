@echo off
if "%1"=="" (
  echo Usage: stop_by_port.bat <port>
  exit /b 1
)
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":%1"') do (
  echo Killing PID %%a using port %1
  taskkill /PID %%a /F
)
echo Done.
