@echo off
REM ============================================================================
REM Script para iniciar o Bot Telegram - Sistema de Aprovação
REM ============================================================================

echo ========================================
echo  Bot Telegram - Sistema de Aprovacao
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

REM Verificar se as dependências estão instaladas
echo [INFO] Verificando dependencias...
python -c "import telegram" 2>nul
if errorlevel 1 (
    echo [AVISO] python-telegram-bot nao instalado!
    echo [INFO] Instalando dependencias...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERRO] Falha ao instalar dependencias!
        pause
        exit /b 1
    )
)

REM Iniciar o bot
echo.
echo [INFO] Iniciando Bot Telegram...
echo        Pressione Ctrl+C para parar
echo.

python run_telegram_bot.py

REM Se o bot encerrar
echo.
echo [INFO] Bot encerrado.
pause
