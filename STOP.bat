@echo off
title Monitor de Precos - Parando...
color 0C

echo.
echo  ================================
echo   Monitor de Precos - ML
echo   Parando tudo...
echo  ================================
echo.

:: Para os containers
cd /d %~dp0
echo  [1/2] Parando containers Docker...
docker compose down
echo.

echo  [2/2] Fechando janela do Prefect...
taskkill /FI "WINDOWTITLE eq Prefect Flow - Monitor de Precos" /F >nul 2>&1

echo.
echo  ================================
echo   Tudo parado com sucesso!
echo  ================================
echo.
pause
