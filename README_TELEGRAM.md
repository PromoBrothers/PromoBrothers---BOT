# 🤖 Bot Telegram - Sistema de Aprovação

Sistema completo de aprovação de mensagens clonadas via Telegram Bot, com aplicação automática de links de afiliado.

## 🚀 Quick Start

### 1. Instalar dependências
```bash
pip install -r requirements.txt
```

### 2. Configurar o Bot

Edite o arquivo `.env`:

```env
# Telegram Bot
TELEGRAM_BOT_TOKEN=seu-token-do-botfather
TELEGRAM_ADMIN_IDS=seu-id-do-telegram

# API Token (gere um seguro)
FLASK_API_TOKEN=seu-token-seguro
```

**Obter token do bot**: Fale com [@BotFather](https://t.me/BotFather) no Telegram
**Obter seu ID**: Fale com [@userinfobot](https://t.me/userinfobot) no Telegram

### 3. Criar tabela no Supabase

Execute o arquivo `supabase_telegram_setup.sql` no Supabase SQL Editor.

### 4. Iniciar o Bot

```bash
python run_telegram_bot.py
```

### 5. Testar a integração

```bash
python test_telegram_integration.py
```

---

## 📋 Comandos do Bot

No Telegram, envie:

- `/start` - Iniciar o bot
- `/pendentes` - Ver mensagens aguardando aprovação
- `/fila` - Ver estatísticas da fila
- `/grupos` - Listar grupos ativos
- `/stats` - Estatísticas gerais

---

## ⚙️ Funcionalidades

### Aprovação de Mensagens

Cada mensagem recebida mostra 4 opções:

#### ✏️ Editar
- Editar título, descrição ou preço
- Ideal para ajustes antes do envio

#### ✅ Aprovar Manual
- Aplica **automaticamente** links de afiliado
- Adiciona à fila (intervalo de 5 min)
- Envia para todos os grupos fixos

#### 🚀 Enviar Agora
- Escolher grupo específico
- Envio imediato (sem fila)
- Links de afiliado aplicados automaticamente

#### 🗑️ Excluir
- Remove a mensagem

---

## 🔗 Sistema de Afiliados

### Aplicação Automática

O bot aplica links de afiliado **automaticamente** ao aprovar:

- **Mercado Livre**: API + cookies (1s) ou fallback mshops
- **Amazon**: Tag de afiliado (`?tag=promobrothers-20`)
- **Outros**: Shopee, Magazine Luiza, Americanas

### Configuração

Os IDs de afiliado são configurados no `.env`:

```env
MERCADOLIVRE_AFFILIATE_ID=seu-id-ml
AMAZON_ASSOCIATES_TAG=seu-tag-amazon
```

---

## 🔌 Integração com WhatsApp Monitor

Configure o WhatsApp Monitor para enviar mensagens ao webhook:

**Endpoint**: `POST http://seu-servidor:5000/telegram/notify-clone`

**Headers**:
```json
{
  "Content-Type": "application/json",
  "Authorization": "Bearer SEU-FLASK-API-TOKEN"
}
```

**Body**:
```json
{
  "mensagem": "Texto da mensagem",
  "imagem_url": "URL da imagem",
  "grupo_origem": "5511999999999@g.us",
  "grupo_origem_nome": "Nome do Grupo",
  "titulo": "Título do produto",
  "preco_atual": 99.90,
  "link_produto": "https://..."
}
```

---

## 📊 Arquitetura

```
WhatsApp Monitor → Webhook → Supabase → Bot Telegram
                                ↓
                        Aprovação Manual
                                ↓
                      Links de Afiliado
                                ↓
                      Envio via WhatsApp
```

---

## 🗄️ Tabelas do Supabase

### `mensagens_pendentes_aprovacao`
Armazena mensagens aguardando aprovação

**Campos principais**:
- `titulo`, `descricao`, `preco_atual`
- `link_produto`, `imagem_url`
- `status`: `pendente`, `aprovada`, `enviada`, `excluida`

### `fila_mensagens_clonadas`
Fila de envio com intervalo de 5 minutos

### `grupos_fixos_agendamento`
Grupos cadastrados para envio automático

---

## 🐛 Troubleshooting

### Bot não inicia
```bash
❌ TELEGRAM_BOT_TOKEN não configurado!
```
**Solução**: Configure no `.env`

### "Acesso negado"
**Solução**: Adicione seu ID em `TELEGRAM_ADMIN_IDS`

### Mensagens não aparecem
**Verificações**:
1. Bot está rodando?
2. Webhook configurado corretamente?
3. Tabela criada no Supabase?

---

## 📝 Documentação Completa

- [CONFIGURAR_TELEGRAM_BOT.md](CONFIGURAR_TELEGRAM_BOT.md) - Guia detalhado
- [supabase_telegram_setup.sql](supabase_telegram_setup.sql) - Setup do banco

---

## 🎯 Exemplo de Uso

1. **Mensagem chega do WhatsApp Monitor**
   ```
   🔔 Nova mensagem detectada no grupo "TESTE EMPRESA"
   ```

2. **Bot envia notificação no Telegram**
   ```
   📦 Produto: Gabinete Gamer...
   💰 Preço: R$ 131,00
   [Botões de ação]
   ```

3. **Você clica em "Aprovar Manual"**
   ```
   ✅ Mensagem aprovada!
   🔗 Links de afiliado aplicados: 1
   📅 Agendada para: 2025-11-27T15:30:00Z
   ```

4. **Ou clica em "Enviar Agora"**
   ```
   📋 Selecione o grupo para envio:
   📤 Grupo Tech Promoções
   📤 Grupo Ofertas BR
   ```

5. **Mensagem enviada com afiliado**
   ```
   ✅ Mensagem enviada com sucesso!
   📤 Grupo: Grupo Tech Promoções
   🔗 Links de afiliado: 1
   ```

---

## ✨ Recursos

- ✅ Aprovação via Telegram
- ✅ Aplicação automática de afiliados
- ✅ Fila de envio inteligente
- ✅ Seleção de grupo de destino
- ✅ Estatísticas em tempo real
- ✅ Suporte a imagens
- ✅ Edição de mensagens
- ✅ Sistema de segurança com tokens

---

## 🔒 Segurança

- Token de autenticação para webhook
- Controle de acesso via `TELEGRAM_ADMIN_IDS`
- RLS (Row Level Security) no Supabase
- Validação de dados em todas as requisições

---

**🎉 Pronto para usar!**
