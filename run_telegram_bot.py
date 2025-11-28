#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# run_telegram_bot.py
"""
Script para iniciar o Bot Telegram de Aprovação de Mensagens
Execute este script em paralelo com a aplicação Flask principal
"""

import os
import sys
from dotenv import load_dotenv

# Configurar encoding UTF-8 no Windows
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

# Carregar variáveis de ambiente
load_dotenv()

# Verificar configurações
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_ADMIN_IDS = os.getenv('TELEGRAM_ADMIN_IDS', '')

if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == 'seu-bot-token-aqui':
    print('[ERRO] TELEGRAM_BOT_TOKEN nao configurado!')
    print('   Configure o token do bot no arquivo .env')
    print('   Consulte o arquivo .env.example para instrucoes')
    sys.exit(1)

if not TELEGRAM_ADMIN_IDS or TELEGRAM_ADMIN_IDS == '123456789,987654321':
    print('[ERRO] TELEGRAM_ADMIN_IDS nao configurado!')
    print('   Configure os IDs dos administradores no arquivo .env')
    print('   Consulte o arquivo .env.example para instrucoes')
    sys.exit(1)

print('[OK] Configuracoes carregadas')
print(f'   Bot Token: {TELEGRAM_BOT_TOKEN[:10]}...')
print(f'   Admins: {TELEGRAM_ADMIN_IDS}')
print('')

# Iniciar o bot
from app.telegram_bot import iniciar_bot_telegram

if __name__ == '__main__':
    print('[INFO] Iniciando Bot Telegram de Aprovacao...')
    print('   Pressione Ctrl+C para parar')
    print('')

    try:
        iniciar_bot_telegram()
    except KeyboardInterrupt:
        print('\n[INFO] Bot encerrado pelo usuario')
    except Exception as e:
        print(f'\n[ERRO] Erro ao iniciar o bot: {e}')
        import traceback
        traceback.print_exc()
        sys.exit(1)
