@echo off
echo ============================================================
echo   BOT TELEGRAM - WEBHOOK (Solucao para Firewall)
echo ============================================================
echo.
echo IMPORTANTE: Antes de executar este script:
echo.
echo 1. Instale o ngrok: https://ngrok.com/download
echo 2. Em outro terminal, execute: ngrok http 5001
echo 3. Copie a URL HTTPS (ex: https://abc123.ngrok.io)
echo 4. Cole no arquivo .env:
echo    TELEGRAM_WEBHOOK_URL=https://abc123.ngrok.io
echo.
echo ============================================================
echo.
pause

python telegram_bot_webhook.py

pause
