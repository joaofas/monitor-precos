@echo off
title Monitor de Precos - Iniciando...
color 0A

echo.
echo  ================================
echo   Monitor de Precos - ML
echo  ================================
echo.

:: Verifica se o Docker está rodando
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo  [!] Docker nao esta rodando.
    echo      Abrindo Docker Desktop...
    start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    echo.
    echo  Aguardando Docker inicializar...
    timeout /t 20 /nobreak >nul
)

:: Sobe os containers
echo  [1/3] Subindo containers...
cd /d %~dp0
docker compose up -d
echo.

:: Aguarda o Prefect ficar pronto
echo  [2/3] Aguardando Prefect inicializar...
timeout /t 10 /nobreak >nul
echo.

:: Abre o navegador
echo  [3/3] Abrindo interfaces...
start "" http://localhost:4200
start "" http://localhost:3000
echo.

:: Inicia o flow em nova janela
echo  Iniciando agendamento do flow...
start "Prefect Flow - Monitor de Precos" cmd /k "cd /d %~dp0src && set PREFECT_API_URL=http://localhost:4200/api && python flow.py"

echo.
echo  ================================
echo   Tudo pronto!
echo.
echo   Prefect UI : http://localhost:4200
echo   Metabase   : http://localhost:3000
echo.
echo   Para parar: rode o STOP.bat
echo  ================================
echo.
pause
