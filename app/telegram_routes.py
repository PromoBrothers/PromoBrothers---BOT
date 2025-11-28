# app/telegram_routes.py
"""
Rotas específicas para o Bot Telegram
"""

from flask import Blueprint, request, jsonify
import os
import logging

# Importar funções do database
from . import database

# Criar logger
logger = logging.getLogger(__name__)

# Criar blueprint
telegram_bp = Blueprint('telegram', __name__, url_prefix='/telegram')


@telegram_bp.route('/notify-clone', methods=['POST'])
def notify_clone():
    """
    Webhook para receber notificações de mensagens clonadas do WhatsApp Monitor.
    Adiciona a mensagem à tabela de aprovação do Telegram.
    """
    try:
        data = request.get_json()

        mensagem = data.get('mensagem', '').strip()
        imagem_url = data.get('imagem_url')
        grupo_origem = data.get('grupo_origem', '')
        grupo_origem_nome = data.get('grupo_origem_nome', 'Grupo desconhecido')
        titulo = data.get('titulo', '')
        preco_atual = data.get('preco_atual')
        link_produto = data.get('link_produto', '')

        if not mensagem and not titulo:
            return jsonify({'success': False, 'error': 'Mensagem ou titulo obrigatorio'}), 400

        logger.info(f'[TELEGRAM] Nova mensagem recebida para aprovacao')
        logger.info(f'[TELEGRAM] Grupo: {grupo_origem_nome}')

        # Upload de imagem se for base64
        imagem_url_final = imagem_url
        if imagem_url and imagem_url.startswith('data:image'):
            logger.info('[TELEGRAM] Fazendo upload de imagem base64...')
            imagem_url_supabase = database.upload_imagem_whatsapp(
                imagem_url,
                titulo or f"Clone de {grupo_origem_nome}"
            )
            if imagem_url_supabase:
                imagem_url_final = imagem_url_supabase
                logger.info('[TELEGRAM] Imagem enviada')

        # Adicionar à tabela de aprovação
        resultado = database.adicionar_mensagem_pendente_aprovacao({
            'titulo': titulo,
            'descricao': mensagem,
            'preco_atual': preco_atual,
            'link_produto': link_produto,
            'imagem_url': imagem_url_final,
            'grupo_origem': grupo_origem,
            'grupo_origem_nome': grupo_origem_nome
        })

        if not resultado['success']:
            return jsonify({
                'success': False,
                'error': f'Erro ao adicionar aprovacao: {resultado.get("error", "Erro desconhecido")}'
            }), 500

        logger.info('[TELEGRAM] Mensagem adicionada para aprovacao')

        # Tentar notificar bot do Telegram (se estiver rodando)
        try:
            from .telegram_bot import notificar_nova_mensagem
            import asyncio

            # Tentar criar um loop de eventos ou usar o existente
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)

            if resultado['data']:
                loop.run_until_complete(notificar_nova_mensagem(resultado['data'][0]))
        except Exception as e:
            logger.warning(f'[TELEGRAM] Nao foi possivel notificar o bot: {e}')
            # Não retorna erro, pois a mensagem foi salva no banco

        return jsonify({
            'success': True,
            'message': 'Mensagem adicionada para aprovacao no Telegram',
            'id': resultado['data'][0]['id'] if resultado['data'] else None
        })

    except Exception as e:
        logger.error(f'[TELEGRAM] Erro no webhook: {str(e)}')
        import traceback
        logger.error(traceback.format_exc())
        return jsonify({'success': False, 'error': str(e)}), 500


@telegram_bp.route('/stats', methods=['GET'])
def stats():
    """Retorna estatísticas das mensagens pendentes no Telegram"""
    try:
        pendentes = database.contar_mensagens_pendentes()
        fila_stats = database.obter_estatisticas_fila()

        return jsonify({
            'success': True,
            'pendentes_aprovacao': pendentes,
            'fila': fila_stats
        })

    except Exception as e:
        logger.error(f'[TELEGRAM] Erro ao buscar estatisticas: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500


# Rotas para interface web de aprovação
from flask import render_template

@telegram_bp.route('/aprovacao', methods=['GET'])
def pagina_aprovacao():
    """Página web para aprovar mensagens"""
    return render_template('aprovacao_telegram.html')


@telegram_bp.route('/api/mensagens-pendentes', methods=['GET'])
def api_mensagens_pendentes():
    """API: Listar mensagens pendentes"""
    try:
        mensagens = database.listar_mensagens_pendentes_aprovacao()
        return jsonify({
            'success': True,
            'mensagens': mensagens
        })
    except Exception as e:
        logger.error(f'[API] Erro ao listar mensagens: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500


@telegram_bp.route('/api/aprovar-mensagem/<int:msg_id>', methods=['POST'])
def api_aprovar_mensagem(msg_id):
    """API: Aprovar uma mensagem"""
    try:
        # Marcar como aprovada
        resultado = database.marcar_mensagem_aprovada(msg_id)

        if not resultado['success']:
            return jsonify({'success': False, 'error': resultado.get('error')}), 500

        return jsonify({'success': True, 'message': 'Mensagem aprovada'})

    except Exception as e:
        logger.error(f'[API] Erro ao aprovar mensagem: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500


@telegram_bp.route('/api/excluir-mensagem/<int:msg_id>', methods=['DELETE'])
def api_excluir_mensagem(msg_id):
    """API: Excluir uma mensagem"""
    try:
        resultado = database.deletar_mensagem_pendente(msg_id)

        if not resultado['success']:
            return jsonify({'success': False, 'error': resultado.get('error')}), 500

        return jsonify({'success': True, 'message': 'Mensagem excluída'})

    except Exception as e:
        logger.error(f'[API] Erro ao excluir mensagem: {e}')
        return jsonify({'success': False, 'error': str(e)}), 500
