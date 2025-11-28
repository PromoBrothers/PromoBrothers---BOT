@echo off
echo ================================================================================
echo            INSTALACAO AUTOMATICA - SISTEMA SELENIUM GRATUITO
echo ================================================================================
echo.

REM Verificar se Python esta instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python nao encontrado! Instale Python 3.8+ primeiro.
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Python encontrado! Verificando versao...
python --version
echo.

REM Instalar dependencias
echo [2/4] Instalando dependencias do Selenium...
pip install selenium webdriver-manager
if %errorlevel% neq 0 (
    echo [ERRO] Falha ao instalar dependencias!
    pause
    exit /b 1
)
echo.

REM Verificar se Chrome esta instalado
echo [3/4] Verificando Google Chrome...
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" (
    echo [OK] Google Chrome encontrado!
) else if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" (
    echo [OK] Google Chrome encontrado!
) else (
    echo [AVISO] Google Chrome nao encontrado!
    echo.
    echo Por favor, instale o Google Chrome:
    echo https://www.google.com/chrome/
    echo.
    echo Deseja abrir o link de download? (S/N)
    set /p resposta=
    if /i "%resposta%"=="S" (
        start https://www.google.com/chrome/
    )
    pause
    exit /b 1
)
echo.

REM Executar teste rapido
echo [4/4] Executando teste rapido...
echo.
python test_quick_selenium.py
echo.

echo ================================================================================
echo                        INSTALACAO CONCLUIDA!
echo ================================================================================
echo.
echo Proximos passos:
echo 1. Configure o arquivo .env (se necessario)
echo 2. Execute: python test_selenium_amazon.py (teste completo)
echo 3. Use normalmente: python run.py
echo.
echo Documentacao completa: SELENIUM_SETUP.md
echo.
pause
