@echo off
cd /d "%~dp0"
echo === Downloading images (with retries) ===
for /l %%i in (1,1,10) do (
  docker pull python:3.12-slim && docker pull mariadb:11 && docker pull proxysql/proxysql:2.7.1 && docker pull redis:7 && docker pull apache/kafka:3.8.0 && goto run
  echo Network error, retry in 5 seconds...
  timeout /t 5 >nul
)
echo Could not download images. Check internet and try again.
pause
exit /b
:run
echo === Starting with clean databases. Open http://localhost:8080/docs in browser ===
docker compose down -v --remove-orphans
docker compose up --build
pause
