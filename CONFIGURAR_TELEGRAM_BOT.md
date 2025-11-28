# 🤖 Configuração do Bot Telegram - Sistema de Aprovação

## 📋 Visão Geral

Este bot Telegram permite gerenciar mensagens clonadas do WhatsApp Monitor diretamente do Telegram, com funcionalidades similares à interface web:

- ✏️ **Editar** mensagens antes de enviar
- ✅ **Aprovar manualmente** (aplicação automática de links de afiliado)
- 🗑️ **Excluir** mensagens indesejadas
- 🚀 **Enviar agora** escolhendo o grupo de destino
- 📊 **Estatísticas** da fila de envio

---

## 🛠️ Configuração Inicial

### 1️⃣ Criar o Bot no Telegram

1. Abra o Telegram e procure por **@BotFather**
2. Envie o comando `/newbot`
3. Escolha um nome para o bot (ex: "Promo Brothers Approval")
4. Escolha um username (ex: "promobrothers_approval_bot")
5. **Copie o token** fornecido (algo como: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2️⃣ Obter seu ID do Telegram

1. Procure por **@userinfobot** no Telegram
2. Envie `/start`
3. **Copie seu ID** (um número como: `987654321`)

### 3️⃣ Configurar o arquivo `.env`

Adicione as seguintes variáveis no arquivo `.env`:

```env
# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_ADMIN_IDS=987654321

# Se tiver múltiplos admins, separe por vírgula:
# TELEGRAM_ADMIN_IDS=987654321,123456789,456789123

# Token para autenticação do webhook (gere um seguro)
FLASK_API_TOKEN=seu-token-seguro-aqui
```

**⚠️ Como gerar um token seguro:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 4️⃣ Instalar Dependências

```bash
pip install python-telegram-bot>=20.0
```

Ou reinstalar todas as dependências:
```bash
pip install -r requirements.txt
```

---

## 🗄️ Criar Tabela no Supabase

Execute este SQL no Supabase para criar a tabela de mensagens pendentes:

```sql
-- Tabela para armazenar mensagens aguardando aprovação no Telegram
CREATE TABLE IF NOT EXISTS mensagens_pendentes_aprovacao (
    id BIGSERIAL PRIMARY KEY,
    titulo TEXT,
    descricao TEXT,
    preco_atual DECIMAL(10, 2),
    link_produto TEXT,
    imagem_url TEXT,
    grupo_origem TEXT,
    grupo_origem_nome TEXT,
    status TEXT DEFAULT 'pendente', -- 'pendente', 'aprovada', 'enviada', 'excluida'
    grupo_destino_id TEXT, -- Grupo para onde foi enviada
    criado_em TIMESTAMPTZ DEFAULT NOW(),
    aprovado_em TIMESTAMPTZ,
    enviado_em TIMESTAMPTZ,
    atualizado_em TIMESTAMPTZ
);

-- Índices para performance
CREATE INDEX IF NOT EXISTS idx_mensagens_pendentes_status ON mensagens_pendentes_aprovacao(status);
CREATE INDEX IF NOT EXISTS idx_mensagens_pendentes_criado ON mensagens_pendentes_aprovacao(criado_em DESC);

-- Comentários
COMMENT ON TABLE mensagens_pendentes_aprovacao IS 'Mensagens do WhatsApp aguardando aprovação via Telegram Bot';
COMMENT ON COLUMN mensagens_pendentes_aprovacao.status IS 'Status: pendente, aprovada, enviada, excluida';
```

---

## 🚀 Como Usar

### Iniciar o Bot

**Opção 1: Script dedicado**
```bash
python run_telegram_bot.py
```

**Opção 2: Em background (Windows)**
```bash
start python run_telegram_bot.py
```

**Opção 3: Em background (Linux/Mac)**
```bash
nohup python run_telegram_bot.py &
```

### Comandos Disponíveis

Após iniciar o bot, abra o Telegram e procure pelo seu bot. Comandos disponíveis:

- `/start` - Mensagem de boas-vindas
- `/pendentes` - Ver mensagens aguardando aprovação
- `/fila` - Estatísticas da fila de envio
- `/grupos` - Listar grupos ativos do WhatsApp
- `/stats` - Estatísticas gerais

---

## 🔄 Fluxo de Aprovação

### 1. Mensagem Recebida do WhatsApp Monitor

Quando uma mensagem é clonada no WhatsApp Monitor, ela é enviada para o webhook:
```
POST http://seu-servidor:5000/telegram/notify-clone
```

### 2. Bot Envia Notificação

O bot envia a mensagem no Telegram com os seguintes botões:

```
┌─────────────────────────────────┐
│  📦 Produto: Gabinete Gamer ... │
│  💰 Preço: R$ 131,00           │
│  👥 Origem: TESTE EMPRESA      │
│                                 │
│  [✏️ Editar] [✅ Aprovar Manual]│
│  [🚀 Enviar Agora] [🗑️ Excluir] │
└─────────────────────────────────┘
```

### 3. Ações Disponíveis

#### ✏️ Editar
- Permite editar título, descrição ou preço
- Ideal para ajustar informações antes de enviar

#### ✅ Aprovar Manual
- Aplica **automaticamente** links de afiliado (Mercado Livre, Amazon, etc.)
- Adiciona à **fila de envio** com intervalo de 5 minutos entre mensagens
- Envia para todos os grupos fixos cadastrados

#### 🚀 Enviar Agora
- Mostra lista de grupos ativos
- Permite escolher o grupo específico para envio
- Envia **imediatamente** (sem fila)
- Aplica links de afiliado automaticamente

#### 🗑️ Excluir
- Remove a mensagem da aprovação
- Não adiciona à fila

---

## 🔗 Integração com WhatsApp Monitor

Para que o WhatsApp Monitor envie mensagens para aprovação no Telegram, configure o webhook no monitor:

### Configuração do Webhook

No seu WhatsApp Monitor, adicione a configuração para enviar mensagens clonadas:

```javascript
// Exemplo de configuração no WhatsApp Monitor
const FLASK_API_URL = 'http://localhost:5000';
const FLASK_API_TOKEN = 'seu-token-seguro-aqui';

async function enviarParaTelegram(mensagem) {
    await fetch(`${FLASK_API_URL}/telegram/notify-clone`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${FLASK_API_TOKEN}`
        },
        body: JSON.stringify({
            mensagem: mensagem.texto,
            imagem_url: mensagem.imagem,
            grupo_origem: mensagem.grupoId,
            grupo_origem_nome: mensagem.grupoNome,
            titulo: mensagem.titulo,
            preco_atual: mensagem.preco,
            link_produto: mensagem.link
        })
    });
}
```

---

## 📊 Sistema de Afiliados

### Aplicação Automática de Links

O bot aplica **automaticamente** os links de afiliado ao aprovar mensagens:

#### Mercado Livre
1. **Método Principal**: API com cookies (configurado no `.env`)
   - Performance: ~1s (com cache)
   - Requer cookies válidos do ML

2. **Fallback**: Parâmetro `mshops`
   - Usado se a API falhar
   - Adiciona `?mshops=seu-id` na URL

#### Amazon
- Adiciona tag de afiliado: `?tag=promobrothers-20`

#### Outros Marketplaces
- Shopee, Magazine Luiza, Americanas (conforme configurado no `.env`)

### Verificação de Links

A função `substituir_links_afiliado()` detecta e substitui automaticamente:
- Links de produtos
- Links encurtados (expande primeiro)
- Links de grupos/WhatsApp/Telegram (substitui pelo link oficial)

---

## 🎯 Grupos de Envio

### Cadastrar Grupos Fixos

Os grupos são gerenciados na interface web em `/afiliados`:

1. Acesse `http://localhost:5000/afiliados`
2. Vá em **Grupos Fixos de Agendamento**
3. Adicione os grupos do WhatsApp
4. Ative/desative conforme necessário

### Como Funciona

- **Aprovar Manual**: Envia para **todos** os grupos fixos ativos (com intervalo de 5 min)
- **Enviar Agora**: Permite escolher **um grupo específico** para envio imediato

---

## 🐛 Solução de Problemas

### Bot não inicia

```bash
❌ ERRO: TELEGRAM_BOT_TOKEN não configurado!
```

**Solução**: Configure o `TELEGRAM_BOT_TOKEN` no arquivo `.env`

---

### "Acesso negado" ao usar comandos

**Solução**: Verifique se seu ID está em `TELEGRAM_ADMIN_IDS` no `.env`

---

### Mensagens não aparecem no Telegram

**Verificações**:
1. O bot está rodando? (`python run_telegram_bot.py`)
2. O webhook está configurado corretamente?
3. O `FLASK_API_TOKEN` está correto no WhatsApp Monitor?
4. A tabela `mensagens_pendentes_aprovacao` existe no Supabase?

---

### Erro ao aprovar mensagem

**Verificações**:
1. Cookies do Mercado Livre estão válidos? (`.env`)
2. A aplicação Flask está rodando?
3. O WhatsApp Monitor está acessível?

---

## 📝 Logs e Monitoramento

### Ver logs do Bot

```bash
python run_telegram_bot.py
```

Logs importantes:
- `✅ Mensagem adicionada para aprovação via Telegram`
- `🔗 X link(s) substituído(s)`
- `✅ Link de afiliado ML gerado via API`
- `⚠️ API não disponível, usando método tradicional`

### Ver estatísticas

No Telegram, envie:
```
/stats
```

Retorna:
```
📊 Estatísticas Gerais

📬 Aprovação:
• Pendentes: 3

📤 Fila de Envio:
• Aguardando: 5
• Enviadas: 42
• Erros: 0

⏰ Próximo envio: 2025-11-27T15:30:00Z
```

---

## 🔒 Segurança

### Token de API

O `FLASK_API_TOKEN` protege o endpoint `/telegram/notify-clone`:

```bash
# Gerar token seguro
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Adicione no `.env`:
```env
FLASK_API_TOKEN=xK7j_aPqR9mN4vB2wE8fL6hG3cY1sT5u
```

### Controle de Acesso

Apenas usuários em `TELEGRAM_ADMIN_IDS` podem:
- Ver mensagens pendentes
- Aprovar/editar/excluir
- Ver estatísticas
- Enviar mensagens

---

## 🚀 Produção

### Deploy Recomendado

1. **Servidor dedicado** para o bot:
   ```bash
   nohup python run_telegram_bot.py > telegram_bot.log 2>&1 &
   ```

2. **Usar systemd** (Linux):

Criar arquivo `/etc/systemd/system/telegram-bot.service`:
```ini
[Unit]
Description=Telegram Approval Bot
After=network.target

[Service]
Type=simple
User=seu-usuario
WorkingDirectory=/caminho/para/Projeto-2026-main
Environment="PATH=/caminho/para/venv/bin"
ExecStart=/caminho/para/venv/bin/python run_telegram_bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Habilitar e iniciar:
```bash
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
sudo systemctl status telegram-bot
```

3. **Monitoramento**:
   - Configure alertas para quando o bot cair
   - Monitore os logs regularmente

---

## 💡 Dicas e Boas Práticas

### Performance

1. **Cache de Afiliados ML**: A primeira geração leva ~5-10s, mas as próximas levam ~1s
2. **Fila de Envio**: Intervalo padrão de 5 min evita spam

### Fluxo de Trabalho Recomendado

1. Configure grupos fixos na interface web
2. Inicie o bot Telegram
3. Mensagens do WhatsApp Monitor chegam automaticamente
4. Aprove/edite via Telegram
5. Mensagens são enviadas automaticamente com links de afiliado

### Manutenção

- **Renovar cookies ML** quando expirarem (~30 dias)
- **Limpar fila** periodicamente (automático após 7 dias)
- **Verificar logs** para identificar problemas

---

## 📞 Suporte

Problemas ou dúvidas? Verifique:

1. Este guia de configuração
2. Logs do bot
3. Logs da aplicação Flask
4. Tabelas no Supabase

---

**🎉 Pronto! Agora você tem um sistema completo de aprovação via Telegram!**
