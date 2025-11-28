#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bot Telegram V2 - Sistema de Aprovação de Mensagens
Usa pyTelegramBotAPI (telebot) ao invés de python-telegram-bot
"""

import os
import sys
from dotenv import load_dotenv
import telebot
from telebot import types
from supabase import create_client
import logging
from datetime import datetime

# Configurar encoding UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

load_dotenv()

# Configuração
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_ADMIN_IDS = [int(id.strip()) for id in os.getenv('TELEGRAM_ADMIN_IDS', '').split(',') if id.strip()]
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Criar bot e cliente Supabase
bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def is_admin(user_id):
    """Verifica se usuário é admin"""
    return user_id in TELEGRAM_ADMIN_IDS

@bot.message_handler(commands=['start'])
def cmd_start(message):
    """Comando /start"""
    if not is_admin(message.from_user.id):
        bot.reply_to(message, '❌ Acesso negado.')
        return

    texto = """
👋 *Bem-vindo ao Promo Brothers - Bot de Aprovação*

🤖 Sistema de aprovação de mensagens clonadas do WhatsApp

📋 *Comandos disponíveis:*
/pendentes - Ver mensagens aguardando aprovação
/fila - Ver fila de envio
/stats - Estatísticas
/help - Ajuda

✨ *Funcionalidades:*
• ✅ Aprovar mensagens manualmente
• 🗑️ Excluir mensagens
• 🚀 Enviar para grupos específicos
• ✏️ Editar antes de enviar
    """

    bot.send_message(message.chat.id, texto, parse_mode='Markdown')

@bot.message_handler(commands=['help'])
def cmd_help(message):
    """Comando /help"""
    if not is_admin(message.from_user.id):
        return

    texto = """
📖 *Ajuda - Promo Brothers Bot*

*Comandos:*
/start - Iniciar bot
/pendentes - Listar mensagens pendentes
/fila - Ver fila de envio
/stats - Estatísticas
/help - Esta ajuda

*Como usar:*
1. Use /pendentes para ver mensagens
2. Clique nos botões para aprovar/excluir
3. Mensagens aprovadas são processadas automaticamente

*Suporte:*
Em caso de problemas, verifique os logs do sistema.
    """

    bot.send_message(message.chat.id, texto, parse_mode='Markdown')

@bot.message_handler(commands=['pendentes'])
def cmd_pendentes(message):
    """Comando /pendentes - Lista mensagens pendentes"""
    if not is_admin(message.from_user.id):
        bot.reply_to(message, '❌ Acesso negado.')
        return

    try:
        # Buscar mensagens pendentes
        response = supabase.table('mensagens_pendentes_aprovacao')\
            .select('*')\
            .eq('status', 'pendente')\
            .order('criado_em', desc=True)\
            .limit(10)\
            .execute()

        mensagens = response.data

        if not mensagens:
            bot.send_message(message.chat.id, '✅ Não há mensagens pendentes!')
            return

        bot.send_message(message.chat.id, f'📬 *{len(mensagens)} mensagens pendentes*\n\nEnviando...', parse_mode='Markdown')

        # Enviar cada mensagem com botões
        for msg in mensagens:
            enviar_mensagem_aprovacao(message.chat.id, msg)

    except Exception as e:
        logger.error(f'Erro ao listar pendentes: {e}')
        bot.send_message(message.chat.id, f'❌ Erro: {str(e)}')

def enviar_mensagem_aprovacao(chat_id, mensagem):
    """Envia uma mensagem com botões de aprovação"""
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
        # Limitar descrição a 500 caracteres
        desc_curta = descricao[:500] + '...' if len(descricao) > 500 else descricao
        texto += f"{desc_curta}\n\n"
    if preco:
        texto += f"💰 R$ {preco:.2f}\n"
    if link:
        texto += f"🔗 [Ver produto]({link})\n"
    texto += f"\n📱 Origem: {grupo_origem}"

    # Criar botões inline
    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_aprovar = types.InlineKeyboardButton('✅ Aprovar', callback_data=f'approve_{msg_id}')
    btn_excluir = types.InlineKeyboardButton('🗑️ Excluir', callback_data=f'delete_{msg_id}')
    markup.add(btn_aprovar, btn_excluir)

    try:
        if imagem and (imagem.startswith('http://') or imagem.startswith('https://')):
            bot.send_photo(
                chat_id,
                imagem,
                caption=texto,
                parse_mode='Markdown',
                reply_markup=markup
            )
        else:
            bot.send_message(
                chat_id,
                texto,
                parse_mode='Markdown',
                reply_markup=markup,
                disable_web_page_preview=False
            )
    except Exception as e:
        logger.error(f'Erro ao enviar mensagem {msg_id}: {e}')
        # Tentar enviar sem imagem
        bot.send_message(
            chat_id,
            texto,
            parse_mode='Markdown',
            reply_markup=markup
        )

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    """Handler para botões inline"""
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, '❌ Acesso negado.')
        return

    try:
        # Parse callback data
        action, msg_id = call.data.split('_')
        msg_id = int(msg_id)

        if action == 'approve':
            # Aprovar mensagem
            supabase.table('mensagens_pendentes_aprovacao').update({
                'status': 'aprovada',
                'aprovado_em': datetime.utcnow().isoformat()
            }).eq('id', msg_id).execute()

            bot.answer_callback_query(call.id, '✅ Mensagem aprovada!')
            bot.edit_message_text(
                '✅ *Mensagem aprovada com sucesso!*',
                call.message.chat.id,
                call.message.message_id,
                parse_mode='Markdown'
            )

        elif action == 'delete':
            # Excluir mensagem
            supabase.table('mensagens_pendentes_aprovacao')\
                .delete()\
                .eq('id', msg_id)\
                .execute()

            bot.answer_callback_query(call.id, '🗑️ Mensagem excluída!')
            bot.edit_message_text(
                '🗑️ *Mensagem excluída*',
                call.message.chat.id,
                call.message.message_id,
                parse_mode='Markdown'
            )

    except Exception as e:
        logger.error(f'Erro no callback: {e}')
        bot.answer_callback_query(call.id, f'❌ Erro: {str(e)}')

@bot.message_handler(commands=['stats'])
def cmd_stats(message):
    """Comando /stats - Estatísticas"""
    if not is_admin(message.from_user.id):
        return

    try:
        # Contar pendentes
        response = supabase.table('mensagens_pendentes_aprovacao')\
            .select('*', count='exact')\
            .eq('status', 'pendente')\
            .execute()
        pendentes = response.count or 0

        # Contar aprovadas
        response_aprovadas = supabase.table('mensagens_pendentes_aprovacao')\
            .select('*', count='exact')\
            .eq('status', 'aprovada')\
            .execute()
        aprovadas = response_aprovadas.count or 0

        texto = f"""
📊 *Estatísticas*

⏳ Pendentes: {pendentes}
✅ Aprovadas: {aprovadas}
📈 Total: {pendentes + aprovadas}
        """

        bot.send_message(message.chat.id, texto, parse_mode='Markdown')

    except Exception as e:
        logger.error(f'Erro ao buscar stats: {e}')
        bot.send_message(message.chat.id, f'❌ Erro: {str(e)}')

@bot.message_handler(commands=['fila'])
def cmd_fila(message):
    """Comando /fila - Ver fila de envio"""
    if not is_admin(message.from_user.id):
        return

    try:
        # Buscar mensagens na fila
        response = supabase.table('fila_mensagens_clonadas')\
            .select('*', count='exact')\
            .eq('status', 'pendente')\
            .execute()

        count = response.count or 0

        texto = f"""
📋 *Fila de Envio*

🔄 Mensagens na fila: {count}

As mensagens são enviadas automaticamente com intervalo de 5 minutos entre cada uma.
        """

        bot.send_message(message.chat.id, texto, parse_mode='Markdown')

    except Exception as e:
        logger.error(f'Erro ao buscar fila: {e}')
        bot.send_message(message.chat.id, f'❌ Erro: {str(e)}')

def main():
    """Iniciar o bot"""
    print('=' * 60)
    print('🤖 Bot Telegram - Promo Brothers V2')
    print('=' * 60)
    print(f'Token: {TELEGRAM_BOT_TOKEN[:10]}...')
    print(f'Admins: {TELEGRAM_ADMIN_IDS}')
    print()
    print('🚀 Iniciando bot...')
    print('   Comandos disponíveis:')
    print('   /start - Iniciar')
    print('   /pendentes - Ver mensagens pendentes')
    print('   /fila - Ver fila')
    print('   /stats - Estatísticas')
    print('   /help - Ajuda')
    print()
    print('   Pressione Ctrl+C para parar')
    print()

    # Iniciar polling
    logger.info('Bot iniciado! Aguardando mensagens...')
    bot.infinity_polling()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\n✅ Bot encerrado pelo usuário')
    except Exception as e:
        print(f'\n❌ Erro: {e}')
        import traceback
        traceback.print_exc()
        sys.exit(1)
