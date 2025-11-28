#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# run_telegram_bot_standalone.py
"""
Bot Telegram Standalone - Funciona sem depender do módulo app
Conecta diretamente ao Supabase sem importar app.database
"""

import os
import sys
import logging
import asyncio
from datetime import datetime
from typing import Optional, Dict, List
from dotenv import load_dotenv

# Configurar encoding UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

load_dotenv()

# Configuração de logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.constants import ParseMode

# Importar Supabase diretamente (SEM usar realtime que tem problema)
from supabase import create_client

# Configurações
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_ADMIN_IDS = [int(id.strip()) for id in os.getenv('TELEGRAM_ADMIN_IDS', '').split(',') if id.strip()]
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')

# Cliente Supabase
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def is_admin(user_id: int) -> bool:
    """Verifica se usuário é admin"""
    return user_id in TELEGRAM_ADMIN_IDS

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /start"""
    user = update.effective_user

    if not is_admin(user.id):
        await update.message.reply_text('❌ Acesso negado.')
        return

    mensagem = """
👋 Bem-vindo ao *Promo Brothers - Bot de Aprovação*

🤖 Este bot permite gerenciar as mensagens clonadas do WhatsApp Monitor.

📋 *Comandos disponíveis:*
/pendentes - Ver mensagens aguardando aprovação
/stats - Estatísticas

✨ Funcionalidades:
• ✅ Aprovar mensagens
• 🗑️ Excluir mensagens
    """

    await update.message.reply_text(mensagem, parse_mode=ParseMode.MARKDOWN)

async def pendentes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Lista mensagens pendentes"""
    user = update.effective_user

    if not is_admin(user.id):
        await update.message.reply_text('❌ Acesso negado.')
        return

    try:
        # Buscar mensagens pendentes no Supabase
        response = supabase.table('mensagens_pendentes_aprovacao').select('*').eq('status', 'pendente').order('criado_em', desc=True).limit(10).execute()

        mensagens = response.data

        if not mensagens:
            await update.message.reply_text('✅ Não há mensagens pendentes!')
            return

        await update.message.reply_text(f'📬 *{len(mensagens)} mensagens pendentes*', parse_mode=ParseMode.MARKDOWN)

        for msg in mensagens:
            await enviar_mensagem_aprovacao(update, msg)

    except Exception as e:
        logger.error(f'Erro ao listar pendentes: {e}')
        await update.message.reply_text(f'❌ Erro: {str(e)}')

async def enviar_mensagem_aprovacao(update: Update, mensagem: Dict):
    """Envia mensagem com botões de aprovação"""
    msg_id = mensagem['id']
    titulo = mensagem.get('titulo', 'Sem título')
    descricao = mensagem.get('descricao', '')
    preco = mensagem.get('preco_atual')
    link = mensagem.get('link_produto', '')
    imagem = mensagem.get('imagem_url')
    grupo_origem = mensagem.get('grupo_origem_nome', 'Desconhecido')

    # Montar texto
    texto = f"*{titulo}*\n\n"
    if descricao:
        texto += f"{descricao}\n\n"
    if preco:
        texto += f"💰 R$ {preco:.2f}\n"
    if link:
        texto += f"🔗 {link}\n"
    texto += f"\n📱 Origem: {grupo_origem}"

    # Botões
    keyboard = [
        [
            InlineKeyboardButton("✅ Aprovar", callback_data=f"approve_{msg_id}"),
            InlineKeyboardButton("🗑️ Excluir", callback_data=f"delete_{msg_id}")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        if imagem:
            await update.effective_chat.send_photo(
                photo=imagem,
                caption=texto,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
        else:
            await update.effective_chat.send_message(
                text=texto,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )
    except Exception as e:
        logger.error(f'Erro ao enviar mensagem: {e}')

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler para botões"""
    query = update.callback_query
    await query.answer()

    if not is_admin(query.from_user.id):
        await query.edit_message_text('❌ Acesso negado.')
        return

    data = query.data
    action, msg_id = data.split('_')
    msg_id = int(msg_id)

    try:
        if action == 'approve':
            # Marcar como aprovada
            supabase.table('mensagens_pendentes_aprovacao').update({
                'status': 'aprovada',
                'aprovado_em': datetime.utcnow().isoformat()
            }).eq('id', msg_id).execute()

            await query.edit_message_text('✅ Mensagem aprovada com sucesso!')

        elif action == 'delete':
            # Deletar mensagem
            supabase.table('mensagens_pendentes_aprovacao').delete().eq('id', msg_id).execute()

            await query.edit_message_text('🗑️ Mensagem excluída.')

    except Exception as e:
        logger.error(f'Erro no callback: {e}')
        await query.edit_message_text(f'❌ Erro: {str(e)}')

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Estatísticas"""
    user = update.effective_user

    if not is_admin(user.id):
        await update.message.reply_text('❌ Acesso negado.')
        return

    try:
        # Contar pendentes
        response = supabase.table('mensagens_pendentes_aprovacao').select('*', count='exact').eq('status', 'pendente').execute()
        pendentes = response.count or 0

        # Contar aprovadas
        response_aprovadas = supabase.table('mensagens_pendentes_aprovacao').select('*', count='exact').eq('status', 'aprovada').execute()
        aprovadas = response_aprovadas.count or 0

        mensagem = f"""
📊 *Estatísticas*

⏳ Pendentes: {pendentes}
✅ Aprovadas: {aprovadas}
        """

        await update.message.reply_text(mensagem, parse_mode=ParseMode.MARKDOWN)

    except Exception as e:
        logger.error(f'Erro ao buscar stats: {e}')
        await update.message.reply_text(f'❌ Erro: {str(e)}')

def main():
    """Iniciar bot"""
    if not TELEGRAM_BOT_TOKEN:
        print('[ERRO] TELEGRAM_BOT_TOKEN não configurado!')
        sys.exit(1)

    print('=' * 60)
    print('🤖 Bot Telegram - Promo Brothers')
    print('=' * 60)
    print(f'Token: {TELEGRAM_BOT_TOKEN[:10]}...')
    print(f'Admins: {TELEGRAM_ADMIN_IDS}')
    print()
    print('🚀 Iniciando bot...')

    # Criar aplicação
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Adicionar handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("pendentes", pendentes))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CallbackQueryHandler(button_callback))

    print('✅ Bot iniciado!')
    print('   Comandos disponíveis no Telegram:')
    print('   /start - Iniciar')
    print('   /pendentes - Ver mensagens pendentes')
    print('   /stats - Estatísticas')
    print()
    print('   Pressione Ctrl+C para parar')
    print()

    # Iniciar polling
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\n✅ Bot encerrado')
    except Exception as e:
        print(f'\n❌ Erro: {e}')
        import traceback
        traceback.print_exc()
        sys.exit(1)
