#!/bin/bash

echo "================================================================================"
echo "           INSTALAÇÃO AUTOMÁTICA - SISTEMA SELENIUM GRATUITO"
echo "================================================================================"
echo ""

# Cores para output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[ERRO]${NC} Python3 não encontrado! Instale Python 3.8+ primeiro."
    echo "Ubuntu/Debian: sudo apt install python3 python3-pip"
    exit 1
fi

echo -e "${GREEN}[1/5]${NC} Python encontrado! Verificando versão..."
python3 --version
echo ""

# Instalar dependências Python
echo -e "${GREEN}[2/5]${NC} Instalando dependências do Selenium..."
pip3 install selenium webdriver-manager
if [ $? -ne 0 ]; then
    echo -e "${RED}[ERRO]${NC} Falha ao instalar dependências!"
    exit 1
fi
echo ""

# Verificar se Chrome está instalado
echo -e "${GREEN}[3/5]${NC} Verificando Google Chrome..."
if command -v google-chrome &> /dev/null; then
    echo -e "${GREEN}[OK]${NC} Google Chrome encontrado!"
    google-chrome --version
elif command -v google-chrome-stable &> /dev/null; then
    echo -e "${GREEN}[OK]${NC} Google Chrome encontrado!"
    google-chrome-stable --version
else
    echo -e "${YELLOW}[AVISO]${NC} Google Chrome não encontrado!"
    echo ""
    echo "Deseja instalar o Google Chrome agora? (s/n)"
    read -r resposta
    if [ "$resposta" = "s" ] || [ "$resposta" = "S" ]; then
        echo "Instalando Google Chrome..."

        # Detectar distribuição Linux
        if [ -f /etc/debian_version ]; then
            # Debian/Ubuntu
            wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
            echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" | sudo tee /etc/apt/sources.list.d/google-chrome.list
            sudo apt-get update
            sudo apt-get install -y google-chrome-stable
        elif [ -f /etc/redhat-release ]; then
            # RedHat/CentOS/Fedora
            sudo yum install -y wget
            wget https://dl.google.com/linux/direct/google-chrome-stable_current_x86_64.rpm
            sudo yum localinstall -y google-chrome-stable_current_x86_64.rpm
            rm google-chrome-stable_current_x86_64.rpm
        else
            echo -e "${YELLOW}[AVISO]${NC} Distribuição não reconhecida. Instale manualmente:"
            echo "https://www.google.com/chrome/"
            exit 1
        fi
    else
        echo "Por favor, instale o Google Chrome manualmente:"
        echo "https://www.google.com/chrome/"
        exit 1
    fi
fi
echo ""

# Verificar outras dependências do sistema
echo -e "${GREEN}[4/5]${NC} Verificando dependências do sistema..."

# Instalar dependências adicionais para headless Chrome
if [ -f /etc/debian_version ]; then
    echo "Instalando dependências adicionais (Debian/Ubuntu)..."
    sudo apt-get install -y \
        wget \
        gnupg \
        unzip \
        libglib2.0-0 \
        libnss3 \
        libgconf-2-4 \
        libfontconfig1 \
        libxss1 \
        libappindicator3-1 \
        libasound2 \
        libatk-bridge2.0-0 \
        libatspi2.0-0 \
        libgtk-3-0 \
        libx11-xcb1 \
        libxcb-dri3-0 \
        libdrm2 \
        libgbm1 \
        libxcomposite1 \
        libxdamage1 \
        libxrandr2 \
        2>/dev/null
fi
echo ""

# Executar teste rápido
echo -e "${GREEN}[5/5]${NC} Executando teste rápido..."
echo ""
python3 test_quick_selenium.py
echo ""

echo "================================================================================"
echo "                       INSTALAÇÃO CONCLUÍDA!"
echo "================================================================================"
echo ""
echo "Próximos passos:"
echo "1. Configure o arquivo .env (se necessário)"
echo "2. Execute: python3 test_selenium_amazon.py (teste completo)"
echo "3. Use normalmente: python3 run.py"
echo ""
echo "Documentação completa: SELENIUM_SETUP.md"
echo ""
