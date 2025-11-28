#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Bot Telegram - Promo Brothers (Webhook com Retry)
Versão melhorada com tratamento de rate limit
"""

import os
import sys
import time
import logging
from dotenv import load_dotenv
import telebot
from flask import Flask, request, jsonify

# Configurar encoding UTF-8 no Windows
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Carregar variáveis de ambiente
load_dotenv()

# Configurações
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_ADMIN_IDS = [int(id.strip()) for id in os.getenv('TELEGRAM_ADMIN_IDS', '').split(',') if id.strip()]
TELEGRAM_WEBHOOK_URL = os.getenv('TELEGRAM_WEBHOOK_URL')

if not TELEGRAM_BOT_TOKEN:
    logger.error('❌ TELEGRAM_BOT_TOKEN não configurado no .env')
    sys.exit(1)

if not TELEGRAM_WEBHOOK_URL:
    logger.error('❌ TELEGRAM_WEBHOOK_URL não configurado no .env')
    sys.exit(1)

# Inicializar bot
bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN, threaded=False)
app = Flask(__name__)

# Importar funções do database
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from app import database

print()
print("=" * 60)
print("🤖 Bot Telegram - Promo Brothers (Webhook v2)")
print("=" * 60)
print(f"Token: {TELEGRAM_BOT_TOKEN[:15]}...")
print(f"Admins: {TELEGRAM_ADMIN_IDS}")
print()
print(f"🔗 Webhook URL: {TELEGRAM_WEBHOOK_URL}")
print()


def configurar_webhook_com_retry(max_tentativas=3):
    """Configura webhook com retry em caso de rate limit"""
    for tentativa in range(1, max_tentativas + 1):
        try:
            print(f"🚀 Configurando webhook (tentativa {tentativa}/{max_tentativas})...")

            # Remover webhook antigo
            bot.remove_webhook()
            logger.info("Webhook removido")
            time.sleep(1)

            # Configurar novo webhook
            webhook_url = f"{TELEGRAM_WEBHOOK_URL}/{TELEGRAM_BOT_TOKEN}"
            bot.set_webhook(url=webhook_url)
            logger.info(f"✅ Webhook configurado: {webhook_url}")

            print("✅ Webhook configurado com sucesso!")
            return True

        except telebot.apihelper.ApiTelegramException as e:
            if "429" in str(e) or "Too Many Requests" in str(e):
                # Rate limit - extrair tempo de espera
                tempo_espera = 60  # Padrão: 60 segundos

                if "retry after" in str(e).lower():
                    try:
                        # Tentar extrair o tempo da mensagem
                        import re
                        match = re.search(r'retry after (\d+)', str(e))
                        if match:
                            tempo_espera = int(match.group(1))
                    except:
                        pass

                print(f"⚠️  Rate limit detectado. Aguardando {tempo_espera} segundos...")
                logger.warning(f"Rate limit: aguardando {tempo_espera}s")

                time.sleep(tempo_espera)

                if tentativa < max_tentativas:
                    print(f"🔄 Tentando novamente...")
                    continue
            else:
                logger.error(f"Erro ao configurar webhook: {e}")
                print(f"❌ Erro: {e}")
                return False

        except Exception as e:
            logger.error(f"Erro inesperado ao configurar webhook: {e}")
            print(f"❌ Erro inesperado: {e}")
            return False

    print("❌ Falha ao configurar webhook após todas as tentativas")
    return False


# ============================================================
# HANDLERS DO BOT
# ============================================================

def verificar_admin(user_id: int) -> bool:
    """Verifica se o usuário é admin"""
    return user_id in TELEGRAM_ADMIN_IDS


@bot.message_handler(commands=['start'])
def cmd_start(message):
    """Comando /start"""
    if not verificar_admin(message.from_user.id):
        bot.reply_to(message, "❌ Acesso negado. Você não tem permissão para usar este bot.")
        return

    texto = """
🤖 *Bot Promo Brothers - Sistema de Aprovação*

Bem-vindo! Este bot permite aprovar mensagens de produtos remotamente.

*Comandos disponíveis:*
/pendentes - Ver mensagens aguardando aprovação
/fila - Ver fila de envio
/stats - Estatísticas do sistema
/help - Ajuda

*Como funciona:*
1. Mensagens do WhatsApp chegam aqui automaticamente
2. Você recebe notificação com os dados do produto
3. Clique em ✅ Aprovar ou 🗑️ Excluir
4. Sistema processa automaticamente

*Uso remoto:*
- Configure uma vez em casa
- Aprove de qualquer lugar (trabalho, celular, etc)
- Notificações em tempo real
    """

    bot.send_message(
        message.chat.id,
        texto,
        parse_mode='Markdown'
    )


@bot.message_handler(commands=['pendentes'])
def cmd_pendentes(message):
    """Lista mensagens pendentes"""
    if not verificar_admin(message.from_user.id):
        bot.reply_to(message, "❌ Acesso negado.")
        return

    try:
        mensagens = database.listar_mensagens_pendentes_aprovacao(limit=10)

        if not mensagens:
            bot.send_message(message.chat.id, "✅ Não há mensagens pendentes no momento.")
            return

        bot.send_message(
            message.chat.id,
            f"📋 *{len(mensagens)} mensagem(ns) aguardando aprovação:*",
            parse_mode='Markdown'
        )

        for msg in mensagens:
            enviar_mensagem_aprovacao(message.chat.id, msg)

    except Exception as e:
        logger.error(f"Erro ao listar pendentes: {e}")
        bot.send_message(message.chat.id, f"❌ Erro ao buscar mensagens: {str(e)}")


@bot.message_handler(commands=['stats'])
def cmd_stats(message):
    """Mostra estatísticas"""
    if not verificar_admin(message.from_user.id):
        bot.reply_to(message, "❌ Acesso negado.")
        return

    try:
        total = database.contar_mensagens_pendentes()

        texto = f"""
📊 *Estatísticas do Sistema*

📬 Mensagens Pendentes: {total}

Use /pendentes para ver as mensagens aguardando aprovação.
        """

        bot.send_message(message.chat.id, texto, parse_mode='Markdown')

    except Exception as e:
        logger.error(f"Erro ao buscar stats: {e}")
        bot.send_message(message.chat.id, f"❌ Erro: {str(e)}")


@bot.message_handler(commands=['help'])
def cmd_help(message):
    """Mostra ajuda"""
    cmd_start(message)


def enviar_mensagem_aprovacao(chat_id: int, mensagem: dict):
    """Envia mensagem formatada com botões de aprovação"""
    try:
        # Formatar texto
        titulo = mensagem.get('titulo', 'Sem título')
        descricao = mensagem.get('descricao', '')
        preco = mensagem.get('preco_atual', 0)
        link = mensagem.get('link_produto', '')
        grupo = mensagem.get('grupo_origem_nome', 'Grupo desconhecido')
        msg_id = mensagem.get('id')

        texto = f"""
📱 *{titulo}*

{descricao[:200]}{'...' if len(descricao) > 200 else ''}

💰 R$ {preco:,.2f}
🔗 [Ver produto]({link})

📱 Origem: {grupo}
        """

        # Criar botões inline
        markup = telebot.types.InlineKeyboardMarkup()
        markup.row(
            telebot.types.InlineKeyboardButton("✅ Aprovar", callback_data=f"aprovar_{msg_id}"),
            telebot.types.InlineKeyboardButton("🗑️ Excluir", callback_data=f"excluir_{msg_id}")
        )

        # Enviar com imagem se houver
        imagem_url = mensagem.get('imagem_url')
        if imagem_url and imagem_url.startswith('http'):
            try:
                bot.send_photo(
                    chat_id,
                    photo=imagem_url,
                    caption=texto,
                    parse_mode='Markdown',
                    reply_markup=markup
                )
            except:
                # Se falhar, enviar só texto
                bot.send_message(
                    chat_id,
                    texto,
                    parse_mode='Markdown',
                    reply_markup=markup,
                    disable_web_page_preview=False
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
        logger.error(f"Erro ao enviar mensagem de aprovação: {e}")


@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    """Handler para botões inline"""
    if not verificar_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ Acesso negado")
        return

    try:
        acao, msg_id = call.data.split('_')
        msg_id = int(msg_id)

        if acao == 'aprovar':
            # Aprovar mensagem
            resultado = database.marcar_mensagem_aprovada(msg_id)

            if resultado['success']:
                bot.answer_callback_query(call.id, "✅ Mensagem aprovada!")
                bot.edit_message_reply_markup(
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=None
                )
                bot.send_message(
                    call.message.chat.id,
                    "✅ *Mensagem aprovada com sucesso!*\n\nSerá processada e enviada aos grupos.",
                    parse_mode='Markdown'
                )
            else:
                bot.answer_callback_query(call.id, f"❌ Erro: {resultado.get('error')}")

        elif acao == 'excluir':
            # Excluir mensagem
            resultado = database.deletar_mensagem_pendente(msg_id)

            if resultado['success']:
                bot.answer_callback_query(call.id, "🗑️ Mensagem excluída!")
                bot.delete_message(call.message.chat.id, call.message.message_id)
                bot.send_message(
                    call.message.chat.id,
                    "🗑️ *Mensagem excluída*",
                    parse_mode='Markdown'
                )
            else:
                bot.answer_callback_query(call.id, f"❌ Erro: {resultado.get('error')}")

    except Exception as e:
        logger.error(f"Erro ao processar callback: {e}")
        bot.answer_callback_query(call.id, f"❌ Erro: {str(e)}")


# ============================================================
# WEBHOOK FLASK
# ============================================================

@app.route(f'/{TELEGRAM_BOT_TOKEN}', methods=['POST'])
def webhook():
    """Recebe atualizações do Telegram via webhook"""
    try:
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return jsonify({'status': 'ok'})
    except Exception as e:
        logger.error(f"Erro ao processar webhook: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({
        'status': 'ok',
        'bot': 'running',
        'mode': 'webhook'
    })


# ============================================================
# MAIN
# ============================================================

if __name__ == '__main__':
    # Configurar webhook com retry
    if not configurar_webhook_com_retry(max_tentativas=3):
        print()
        print("❌ Não foi possível configurar o webhook.")
        print("   Verifique se:")
        print("   1. O ngrok está rodando")
        print("   2. A URL no .env está correta")
        print("   3. Aguarde alguns minutos e tente novamente")
        print()
        sys.exit(1)

    print()
    print("📡 Bot rodando em modo webhook")
    print(f"   Porta: 5001")
    print(f"   Endpoint: /{TELEGRAM_BOT_TOKEN}")
    print()
    print("   Pressione Ctrl+C para parar")
    print()

    # Iniciar servidor Flask
    try:
        app.run(host='0.0.0.0', port=5001, debug=False)
    except KeyboardInterrupt:
        print()
        print("🛑 Bot encerrado pelo usuário")
        bot.remove_webhook()
        print("✅ Webhook removido")
