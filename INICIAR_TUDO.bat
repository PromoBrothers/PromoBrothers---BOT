@echo off
title Sistema Promo Brothers - Completo
color 0A

echo.
echo ============================================================
echo   SISTEMA PROMO BROTHERS - INICIALIZACAO COMPLETA
echo ============================================================
echo.
echo Este script iniciara TUDO que voce precisa:
echo   1. Flask (porta 5000) - Sistema principal
echo   2. Bot Telegram Webhook (porta 5001)
echo.
echo IMPORTANTE: Antes de executar:
echo   - Instale ngrok: https://ngrok.com/download
echo   - Em OUTRO terminal, execute: ngrok http 5001
echo   - Copie a URL HTTPS e adicione no .env:
echo     TELEGRAM_WEBHOOK_URL=https://sua-url.ngrok.io
echo.
echo ============================================================
echo.
pause

echo.
echo [1/2] Iniciando Flask (porta 5000)...
start "Flask - Promo Brothers" cmd /k python run.py

timeout /t 3 /nobreak > nul

echo [2/2] Iniciando Bot Telegram (porta 5001)...
start "Bot Telegram - Webhook" cmd /k python telegram_bot_webhook.py

timeout /t 2 /nobreak > nul

echo.
echo ============================================================
echo   SISTEMA INICIADO COM SUCESSO!
echo ============================================================
echo.
echo Flask rodando em: http://localhost:5000
echo Bot Telegram rodando em: http://localhost:5001
echo.
echo Abra o Telegram e envie /start para @PBrothersBot
echo.
echo Para parar: Feche as janelas abertas
echo ============================================================
echo.
pause
