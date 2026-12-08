@echo off
cd /d "%~dp0"
echo === Warm up cache ===
curl -s http://localhost:8080/user/1 >nul
echo.
echo === WITH cache ===
docker run --rm --network pizza_architecture_default williamyeh/wrk -t2 -c50 -d15s --latency "http://app:8080/user/1?use_cache=true"
echo.
echo === WITHOUT cache ===
docker run --rm --network pizza_architecture_default williamyeh/wrk -t2 -c50 -d15s --latency "http://app:8080/user/1?use_cache=false"
pause
