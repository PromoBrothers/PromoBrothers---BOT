#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bot Telegram com Webhook - Solução para firewall
Usa webhook ao invés de polling para contornar bloqueios
"""

import os
import sys
from dotenv import load_dotenv
import telebot
from telebot import types
from supabase import create_client
import logging
from datetime import datetime
from flask import Flask, request, jsonify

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
WEBHOOK_URL = os.getenv('TELEGRAM_WEBHOOK_URL', '')  # URL do ngrok

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Criar bot e cliente Supabase
bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN, threaded=False)
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# Criar Flask app para receber webhooks
app = Flask(__name__)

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
    """

    bot.send_message(message.chat.id, texto, parse_mode='Markdown')

@bot.message_handler(commands=['pendentes'])
def cmd_pendentes(message):
    """Comando /pendentes - Lista mensagens pendentes"""
    if not is_admin(message.from_user.id):
        bot.reply_to(message, '❌ Acesso negado.')
        return

    try:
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

    texto = f"*{titulo}*\n\n"
    if descricao:
        desc_curta = descricao[:500] + '...' if len(descricao) > 500 else descricao
        texto += f"{desc_curta}\n\n"
    if preco:
        texto += f"💰 R$ {preco:.2f}\n"
    if link:
        texto += f"🔗 [Ver produto]({link})\n"
    texto += f"\n📱 Origem: {grupo_origem}"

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
        action, msg_id = call.data.split('_')
        msg_id = int(msg_id)

        if action == 'approve':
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
        response = supabase.table('mensagens_pendentes_aprovacao')\
            .select('*', count='exact')\
            .eq('status', 'pendente')\
            .execute()
        pendentes = response.count or 0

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
        response = supabase.table('fila_mensagens_clonadas')\
            .select('*', count='exact')\
            .eq('status', 'pendente')\
            .execute()

        count = response.count or 0

        texto = f"""
📋 *Fila de Envio*

🔄 Mensagens na fila: {count}

As mensagens são enviadas automaticamente com intervalo de 5 minutos.
        """

        bot.send_message(message.chat.id, texto, parse_mode='Markdown')

    except Exception as e:
        logger.error(f'Erro ao buscar fila: {e}')
        bot.send_message(message.chat.id, f'❌ Erro: {str(e)}')

# Rota para receber webhooks do Telegram
@app.route(f'/{TELEGRAM_BOT_TOKEN}', methods=['POST'])
def webhook():
    """Recebe atualizações do Telegram via webhook"""
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return jsonify({'status': 'ok'})
    else:
        return jsonify({'error': 'Invalid content type'}), 400

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({'status': 'ok', 'bot': 'running'})

def set_webhook(webhook_url):
    """Configura o webhook do bot"""
    full_url = f"{webhook_url}/{TELEGRAM_BOT_TOKEN}"
    try:
        bot.remove_webhook()
        logger.info(f'Webhook removido')

        result = bot.set_webhook(url=full_url)
        if result:
            logger.info(f'✅ Webhook configurado: {full_url}')
            return True
        else:
            logger.error('❌ Falha ao configurar webhook')
            return False
    except Exception as e:
        logger.error(f'Erro ao configurar webhook: {e}')
        return False

def main():
    """Iniciar o bot com webhook"""
    print('=' * 60)
    print('🤖 Bot Telegram - Promo Brothers (Webhook)')
    print('=' * 60)
    print(f'Token: {TELEGRAM_BOT_TOKEN[:10]}...')
    print(f'Admins: {TELEGRAM_ADMIN_IDS}')
    print()

    if not WEBHOOK_URL:
        print('❌ ERRO: TELEGRAM_WEBHOOK_URL não configurado no .env')
        print()
        print('📋 INSTRUÇÕES:')
        print('1. Baixe ngrok: https://ngrok.com/download')
        print('2. Execute: ngrok http 5001')
        print('3. Copie a URL HTTPS (ex: https://abc123.ngrok.io)')
        print('4. Adicione no .env:')
        print('   TELEGRAM_WEBHOOK_URL=https://abc123.ngrok.io')
        print()
        sys.exit(1)

    print(f'🔗 Webhook URL: {WEBHOOK_URL}')
    print()
    print('🚀 Configurando webhook...')

    if set_webhook(WEBHOOK_URL):
        print('✅ Webhook configurado com sucesso!')
        print()
        print('📡 Bot rodando em modo webhook')
        print('   Porta: 5001')
        print('   Endpoint: /{}'.format(TELEGRAM_BOT_TOKEN))
        print()
        print('   Pressione Ctrl+C para parar')
        print()

        # Iniciar Flask
        app.run(host='0.0.0.0', port=5001, debug=False)
    else:
        print('❌ Falha ao configurar webhook')
        sys.exit(1)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\n✅ Bot encerrado pelo usuário')
        bot.remove_webhook()
    except Exception as e:
        print(f'\n❌ Erro: {e}')
        import traceback
        traceback.print_exc()
        sys.exit(1)
