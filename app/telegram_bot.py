# app/telegram_bot.py
"""
Bot Telegram para aprovação de mensagens clonadas
Replica funcionalidades do WhatsApp Monitor com botões interativos
"""

import os
import logging
import asyncio
from datetime import datetime
from typing import Optional, Dict, List
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
    ConversationHandler
)
from telegram.constants import ParseMode
from dotenv import load_dotenv

load_dotenv()

# Configuração de logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Importações lazy para evitar problemas de dependência circular
# database e routes serão importados apenas quando necessário
database = None
aplicar_afiliado_ml = None
substituir_links_afiliado = None

def _lazy_import():
    """Importa database e routes apenas quando necessário"""
    global database, aplicar_afiliado_ml, substituir_links_afiliado
    if database is None:
        from . import database as db_module
        from .routes import aplicar_afiliado_ml as apl_ml, substituir_links_afiliado as subst_links
        database = db_module
        aplicar_afiliado_ml = apl_ml
        substituir_links_afiliado = subst_links
    return database, aplicar_afiliado_ml, substituir_links_afiliado

# Estados para conversação
EDITANDO_TITULO, EDITANDO_DESCRICAO, EDITANDO_PRECO, SELECIONANDO_GRUPO = range(4)

# Configurações do Telegram
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_ADMIN_IDS = [int(id.strip()) for id in os.getenv('TELEGRAM_ADMIN_IDS', '').split(',') if id.strip()]


class TelegramApprovalBot:
    """Bot Telegram para aprovação de mensagens clonadas"""

    def __init__(self):
        self.application = None
        self.grupos_whatsapp = []  # Cache de grupos do WhatsApp

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /start - Boas-vindas"""
        user = update.effective_user

        if not self.is_admin(user.id):
            await update.message.reply_text('❌ Acesso negado. Você não é um administrador autorizado.')
            return

        mensagem = f"""
👋 Bem-vindo ao *Promo Brothers - Bot de Aprovação*

🤖 Este bot permite gerenciar as mensagens clonadas do WhatsApp Monitor.

📋 *Comandos disponíveis:*
/pendentes - Ver mensagens aguardando aprovação
/fila - Ver fila de envio
/grupos - Listar grupos do WhatsApp
/stats - Estatísticas

✨ Funcionalidades:
• ✏️ Editar mensagens
• ✅ Aprovar manualmente
• 🗑️ Excluir mensagens
• 🚀 Enviar agora
• 📊 Escolher grupo de destino
        """

        await update.message.reply_text(mensagem, parse_mode=ParseMode.MARKDOWN)

    def is_admin(self, user_id: int) -> bool:
        """Verifica se o usuário é administrador"""
        return user_id in TELEGRAM_ADMIN_IDS

    async def pendentes(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Lista mensagens pendentes de aprovação"""
        db, _, _ = _lazy_import()  # Importação lazy

        user = update.effective_user

        if not self.is_admin(user.id):
            await update.message.reply_text('❌ Acesso negado.')
            return

        # Buscar mensagens pendentes de aprovação
        mensagens = db.listar_mensagens_pendentes_aprovacao()

        if not mensagens:
            await update.message.reply_text('✅ Não há mensagens pendentes de aprovação!')
            return

        await update.message.reply_text(f'📬 *{len(mensagens)} mensagens pendentes*\n\nEnviando...', parse_mode=ParseMode.MARKDOWN)

        # Enviar cada mensagem com botões
        for msg in mensagens:
            await self.enviar_mensagem_aprovacao(update, msg)

    async def enviar_mensagem_aprovacao(self, update: Update, mensagem: Dict):
        """Envia uma mensagem para aprovação com botões inline"""
        msg_id = mensagem['id']
        titulo = mensagem.get('titulo', 'Sem título')
        preco = mensagem.get('preco_atual', 'N/A')
        link = mensagem.get('link_produto', '')
        imagem = mensagem.get('imagem_url', '')
        grupo_origem = mensagem.get('grupo_origem_nome', 'Desconhecido')
        descricao = mensagem.get('descricao', '')

        # Montar texto da mensagem
        texto = f"""
🔔 *Nova Mensagem Clonada*

📦 *Produto:* {titulo}
💰 *Preço:* R$ {preco}
👥 *Origem:* {grupo_origem}

📝 *Descrição:*
{descricao[:200]}{'...' if len(descricao) > 200 else ''}

🔗 *Link:* {link[:50]}...
        """

        # Criar botões
        keyboard = [
            [
                InlineKeyboardButton("✏️ Editar", callback_data=f"edit_{msg_id}"),
                InlineKeyboardButton("✅ Aprovar Manual", callback_data=f"approve_{msg_id}")
            ],
            [
                InlineKeyboardButton("🚀 Enviar Agora", callback_data=f"send_now_{msg_id}"),
                InlineKeyboardButton("🗑️ Excluir", callback_data=f"delete_{msg_id}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        # Enviar mensagem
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
            logger.error(f'Erro ao enviar mensagem de aprovação: {e}')
            # Tentar sem imagem se falhar
            await update.effective_chat.send_message(
                text=texto,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )

    async def callback_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Manipula cliques nos botões inline"""
        query = update.callback_query
        await query.answer()

        data = query.data
        parts = data.split('_')
        action = parts[0]
        msg_id = int(parts[1]) if len(parts) > 1 else None

        if action == 'edit':
            await self.mostrar_opcoes_edicao(query, msg_id)
        elif action == 'approve':
            await self.aprovar_mensagem(query, msg_id)
        elif action == 'send':
            if parts[1] == 'now':
                await self.mostrar_grupos_envio(query, msg_id)
        elif action == 'delete':
            await self.excluir_mensagem(query, msg_id)
        elif action == 'grupo':
            # Enviar para grupo específico
            grupo_id = '_'.join(parts[1:-1])  # Reconstruir ID do grupo
            await self.enviar_para_grupo(query, msg_id, grupo_id)
        elif action == 'edittitle':
            await self.iniciar_edicao_titulo(query, msg_id)
        elif action == 'editdesc':
            await self.iniciar_edicao_descricao(query, msg_id)
        elif action == 'editprice':
            await self.iniciar_edicao_preco(query, msg_id)
        elif action == 'back':
            # Voltar para mensagem original
            mensagem = database.obter_mensagem_pendente(msg_id)
            if mensagem:
                await self.enviar_mensagem_aprovacao(update, mensagem)

    async def mostrar_opcoes_edicao(self, query, msg_id: int):
        """Mostra opções de edição"""
        keyboard = [
            [InlineKeyboardButton("✏️ Editar Título", callback_data=f"edittitle_{msg_id}")],
            [InlineKeyboardButton("📝 Editar Descrição", callback_data=f"editdesc_{msg_id}")],
            [InlineKeyboardButton("💰 Editar Preço", callback_data=f"editprice_{msg_id}")],
            [InlineKeyboardButton("◀️ Voltar", callback_data=f"back_{msg_id}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_reply_markup(reply_markup=reply_markup)

    async def aprovar_mensagem(self, query, msg_id: int):
        """Aprova uma mensagem e adiciona à fila de envio"""
        try:
            # Buscar mensagem
            mensagem = database.obter_mensagem_pendente(msg_id)
            if not mensagem:
                await query.edit_message_text('❌ Mensagem não encontrada!')
                return

            # Aplicar links de afiliado
            texto_original = mensagem.get('descricao', '')
            texto_com_afiliado, links_substituidos = substituir_links_afiliado(texto_original)

            # Aplicar afiliado ML se houver link
            link_produto = mensagem.get('link_produto', '')
            if 'mercadolivre.com' in link_produto.lower():
                link_produto = aplicar_afiliado_ml(link_produto)

            # Adicionar à fila de envio
            resultado = database.adicionar_mensagem_fila({
                'mensagem_original': texto_original,
                'mensagem_com_afiliado': texto_com_afiliado,
                'imagem_url': mensagem.get('imagem_url'),
                'grupo_origem': mensagem.get('grupo_origem', ''),
                'grupo_origem_nome': mensagem.get('grupo_origem_nome', ''),
                'link_produto': link_produto,
                'preco_atual': mensagem.get('preco_atual'),
                'titulo': mensagem.get('titulo')
            })

            if resultado['success']:
                # Marcar como aprovada
                database.marcar_mensagem_aprovada(msg_id)

                await query.edit_message_text(
                    f"✅ *Mensagem aprovada!*\n\n"
                    f"🔗 Links de afiliado aplicados: {len(links_substituidos)}\n"
                    f"📅 Agendada para: {resultado.get('agendamento', 'N/A')}",
                    parse_mode=ParseMode.MARKDOWN
                )
            else:
                await query.edit_message_text(f"❌ Erro ao aprovar: {resultado.get('error')}")

        except Exception as e:
            logger.error(f'Erro ao aprovar mensagem: {e}')
            await query.edit_message_text(f'❌ Erro ao aprovar: {str(e)}')

    async def mostrar_grupos_envio(self, query, msg_id: int):
        """Mostra lista de grupos para envio imediato"""
        try:
            # Buscar grupos ativos
            grupos = database.listar_grupos_fixos_ativos()

            if not grupos:
                await query.edit_message_text('❌ Nenhum grupo ativo cadastrado!')
                return

            # Criar botões para cada grupo
            keyboard = []
            for grupo in grupos:
                grupo_id = grupo['grupo_id']
                grupo_nome = grupo['grupo_nome']
                keyboard.append([
                    InlineKeyboardButton(
                        f"📤 {grupo_nome}",
                        callback_data=f"grupo_{grupo_id}_{msg_id}"
                    )
                ])

            keyboard.append([InlineKeyboardButton("◀️ Voltar", callback_data=f"back_{msg_id}")])
            reply_markup = InlineKeyboardMarkup(keyboard)

            await query.edit_message_text(
                '📋 *Selecione o grupo para envio:*',
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=reply_markup
            )

        except Exception as e:
            logger.error(f'Erro ao mostrar grupos: {e}')
            await query.edit_message_text(f'❌ Erro: {str(e)}')

    async def enviar_para_grupo(self, query, msg_id: int, grupo_id: str):
        """Envia mensagem imediatamente para o grupo selecionado"""
        try:
            # Buscar mensagem
            mensagem = database.obter_mensagem_pendente(msg_id)
            if not mensagem:
                await query.edit_message_text('❌ Mensagem não encontrada!')
                return

            # Aplicar links de afiliado
            texto_original = mensagem.get('descricao', '')
            texto_com_afiliado, links_substituidos = substituir_links_afiliado(texto_original)

            # Aplicar afiliado ML se houver link
            link_produto = mensagem.get('link_produto', '')
            if 'mercadolivre.com' in link_produto.lower():
                link_produto = aplicar_afiliado_ml(link_produto)

            # Enviar via WhatsApp Monitor
            import requests
            whatsapp_url = os.getenv('WHATSAPP_MONITOR_URL', 'http://localhost:3001')

            payload = {
                'groupId': grupo_id,
                'message': texto_com_afiliado,
                'imageUrl': mensagem.get('imagem_url')
            }

            response = requests.post(f'{whatsapp_url}/send-message', json=payload, timeout=30)

            if response.status_code == 200:
                # Marcar como enviada
                database.marcar_mensagem_enviada(msg_id, grupo_id)

                await query.edit_message_text(
                    f"✅ *Mensagem enviada com sucesso!*\n\n"
                    f"📤 Grupo: {grupo_id}\n"
                    f"🔗 Links de afiliado: {len(links_substituidos)}",
                    parse_mode=ParseMode.MARKDOWN
                )
            else:
                await query.edit_message_text(
                    f"❌ Erro ao enviar: {response.status_code}\n{response.text}"
                )

        except Exception as e:
            logger.error(f'Erro ao enviar para grupo: {e}')
            await query.edit_message_text(f'❌ Erro: {str(e)}')

    async def excluir_mensagem(self, query, msg_id: int):
        """Exclui uma mensagem pendente"""
        try:
            database.deletar_mensagem_pendente(msg_id)
            await query.edit_message_text('🗑️ *Mensagem excluída!*', parse_mode=ParseMode.MARKDOWN)
        except Exception as e:
            logger.error(f'Erro ao excluir mensagem: {e}')
            await query.edit_message_text(f'❌ Erro: {str(e)}')

    async def fila(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Mostra estatísticas da fila de envio"""
        user = update.effective_user

        if not self.is_admin(user.id):
            await update.message.reply_text('❌ Acesso negado.')
            return

        stats = database.obter_estatisticas_fila()

        mensagem = f"""
📊 *Estatísticas da Fila*

⏳ Pendentes: {stats['pendentes']}
✅ Enviadas: {stats['enviadas']}
❌ Erros: {stats['erros']}

⏰ Próximo envio: {stats['proximo_envio'] or 'N/A'}
        """

        await update.message.reply_text(mensagem, parse_mode=ParseMode.MARKDOWN)

    async def grupos(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Lista grupos do WhatsApp ativos"""
        user = update.effective_user

        if not self.is_admin(user.id):
            await update.message.reply_text('❌ Acesso negado.')
            return

        grupos = database.listar_grupos_fixos_ativos()

        if not grupos:
            await update.message.reply_text('❌ Nenhum grupo ativo cadastrado!')
            return

        mensagem = "📋 *Grupos Ativos:*\n\n"
        for grupo in grupos:
            mensagem += f"• {grupo['grupo_nome']} (`{grupo['grupo_id']}`)\n"

        await update.message.reply_text(mensagem, parse_mode=ParseMode.MARKDOWN)

    async def stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Mostra estatísticas gerais"""
        user = update.effective_user

        if not self.is_admin(user.id):
            await update.message.reply_text('❌ Acesso negado.')
            return

        # Buscar estatísticas
        pendentes = database.contar_mensagens_pendentes()
        fila_stats = database.obter_estatisticas_fila()

        mensagem = f"""
📊 *Estatísticas Gerais*

📬 *Aprovação:*
• Pendentes: {pendentes}

📤 *Fila de Envio:*
• Aguardando: {fila_stats['pendentes']}
• Enviadas: {fila_stats['enviadas']}
• Erros: {fila_stats['erros']}

⏰ Próximo envio: {fila_stats['proximo_envio'] or 'Nenhum agendado'}
        """

        await update.message.reply_text(mensagem, parse_mode=ParseMode.MARKDOWN)

    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Manipula erros"""
        logger.error(f'Erro no bot: {context.error}')

        if update and update.effective_message:
            await update.effective_message.reply_text(
                '❌ Ocorreu um erro ao processar sua solicitação.'
            )

    def run(self):
        """Inicia o bot"""
        if not TELEGRAM_BOT_TOKEN:
            logger.error('TELEGRAM_BOT_TOKEN não configurado!')
            return

        if not TELEGRAM_ADMIN_IDS:
            logger.error('TELEGRAM_ADMIN_IDS não configurado!')
            return

        # Criar aplicação
        self.application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

        # Registrar handlers
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("pendentes", self.pendentes))
        self.application.add_handler(CommandHandler("fila", self.fila))
        self.application.add_handler(CommandHandler("grupos", self.grupos))
        self.application.add_handler(CommandHandler("stats", self.stats))
        self.application.add_handler(CallbackQueryHandler(self.callback_handler))

        # Handler de erros
        self.application.add_error_handler(self.error_handler)

        # Iniciar bot
        logger.info('🤖 Bot Telegram iniciado!')
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)


# Variável global para armazenar a instância do bot
_bot_instance = None

# Função para iniciar o bot em thread separada
def iniciar_bot_telegram():
    """Inicia o bot em thread separada"""
    global _bot_instance
    _bot_instance = TelegramApprovalBot()
    _bot_instance.run()


async def notificar_nova_mensagem(mensagem: Dict):
    """
    Notifica o bot sobre uma nova mensagem pendente.
    Esta função é chamada pelo webhook quando uma mensagem é adicionada.

    Args:
        mensagem: Dados da mensagem pendente
    """
    try:
        if not _bot_instance or not _bot_instance.application:
            logger.warning('⚠️ Bot não está rodando, mensagem será visível com /pendentes')
            return

        # Enviar notificação para cada admin
        for admin_id in TELEGRAM_ADMIN_IDS:
            try:
                # Criar um update fake para enviar a mensagem
                class FakeUpdate:
                    def __init__(self, admin_id):
                        self.effective_chat = type('obj', (object,), {'id': admin_id})()

                fake_update = FakeUpdate(admin_id)
                await _bot_instance.enviar_mensagem_aprovacao(fake_update, mensagem)

                logger.info(f'✅ Notificação enviada para admin {admin_id}')

            except Exception as e:
                logger.error(f'❌ Erro ao notificar admin {admin_id}: {e}')

    except Exception as e:
        logger.error(f'❌ Erro ao notificar nova mensagem: {e}')


if __name__ == '__main__':
    iniciar_bot_telegram()
