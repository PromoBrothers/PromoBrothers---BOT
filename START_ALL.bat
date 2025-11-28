@echo off
REM ============================================================================
REM Script para iniciar Flask + Telegram Bot simultaneamente
REM ============================================================================

echo ========================================
echo  Iniciando Sistema Completo
echo  Flask + Telegram Bot
echo ========================================
echo.

REM Verificar se o ambiente virtual existe
if not exist ".venv\Scripts\activate.bat" (
    echo [ERRO] Ambiente virtual nao encontrado!
    echo        Execute: python -m venv .venv
    pause
    exit /b 1
)

REM Ativar ambiente virtual
echo [INFO] Ativando ambiente virtual...
call .venv\Scripts\activate.bat

REM Verificar dependências
echo [INFO] Verificando dependencias...
python -c "import telegram" 2>nul
if errorlevel 1 (
    echo [AVISO] Instalando dependencias...
    pip install -r requirements.txt
)

echo.
echo ========================================
echo  Iniciando servicos em background...
echo ========================================
echo.

REM Iniciar Flask em nova janela
echo [1/2] Iniciando Flask (porta 5000)...
start "Flask - Promo Brothers" cmd /k "call .venv\Scripts\activate.bat && python run.py"

REM Aguardar 3 segundos para Flask iniciar
timeout /t 3 /nobreak >nul

REM Iniciar Telegram Bot em nova janela
echo [2/2] Iniciando Telegram Bot...
start "Telegram Bot - Aprovacao" cmd /k "call .venv\Scripts\activate.bat && python run_telegram_bot.py"

echo.
echo ========================================
echo  Sistema Iniciado!
echo ========================================
echo.
echo  Flask:         http://localhost:5000
echo  Telegram Bot:  Rodando em background
echo.
echo  Para parar: Feche as janelas dos servicos
echo.

pause
