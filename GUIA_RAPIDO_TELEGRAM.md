# 🚀 Guia Rápido - Bot Telegram

## ⚡ Setup em 5 Minutos

### 1️⃣ Criar o Bot
1. Abra o Telegram
2. Procure: `@BotFather`
3. Envie: `/newbot`
4. Copie o **token**

### 2️⃣ Obter seu ID
1. Procure: `@userinfobot`
2. Envie: `/start`
3. Copie o **ID**

### 3️⃣ Configurar
Edite `.env`:
```env
TELEGRAM_BOT_TOKEN=cole-o-token-aqui
TELEGRAM_ADMIN_IDS=cole-seu-id-aqui
FLASK_API_TOKEN=gere-token-seguro
```

Gerar token seguro:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 4️⃣ Criar Tabela
Execute `supabase_telegram_setup.sql` no Supabase

### 5️⃣ Iniciar
**Windows:**
```bash
START_ALL.bat
```

**Linux/Mac:**
```bash
python run.py &
python run_telegram_bot.py &
```

---

## 📱 Como Usar

### Receber Mensagens

Quando uma mensagem for clonada no WhatsApp, você recebe no Telegram:

```
┌─────────────────────────────────┐
│ 🔔 Nova Mensagem Clonada        │
│                                 │
│ 📦 Produto: Gabinete Gamer...  │
│ 💰 Preço: R$ 131,00            │
│ 👥 Origem: TESTE EMPRESA       │
│                                 │
│ 📝 Descrição:                   │
│ Promoção imperdível! ...       │
│                                 │
│ 🔗 Link: https://...            │
│                                 │
│ [✏️ Editar] [✅ Aprovar Manual] │
│ [🚀 Enviar Agora] [🗑️ Excluir]  │
└─────────────────────────────────┘
```

### Ações Disponíveis

#### ✏️ Editar
Clique → Escolha:
- Editar Título
- Editar Descrição
- Editar Preço

#### ✅ Aprovar Manual
- Aplica links de afiliado **automaticamente**
- Adiciona à fila (intervalo 5 min)
- Envia para **todos** os grupos fixos

#### 🚀 Enviar Agora
- Mostra lista de grupos
- Escolha **um** grupo específico
- Envia **imediatamente**
- Links de afiliado aplicados

#### 🗑️ Excluir
- Remove da aprovação
- Não envia para ninguém

---

## 🎯 Fluxo Completo

```
1. Mensagem chega do WhatsApp
   ↓
2. Notificação no Telegram
   ↓
3. Você clica "Aprovar Manual"
   ↓
4. Sistema aplica links de afiliado
   ↓
5. Adiciona à fila (5 min de intervalo)
   ↓
6. Envia para todos os grupos fixos
```

---

## 📋 Comandos Úteis

### `/pendentes`
Ver todas as mensagens aguardando aprovação

### `/fila`
Ver estatísticas da fila:
```
📊 Estatísticas da Fila

⏳ Pendentes: 3
✅ Enviadas: 42
❌ Erros: 0

⏰ Próximo envio: 15:30:00
```

### `/grupos`
Listar grupos ativos:
```
📋 Grupos Ativos:

• Grupo Tech Promoções
• Grupo Ofertas BR
• Grupo Eletrônicos
```

### `/stats`
Estatísticas gerais:
```
📊 Estatísticas Gerais

📬 Aprovação:
• Pendentes: 5

📤 Fila de Envio:
• Aguardando: 3
• Enviadas: 42
• Erros: 0
```

---

## 🔗 Afiliados Automáticos

### O que é aplicado automaticamente?

Ao aprovar uma mensagem, o sistema:

1. **Detecta links** na mensagem
2. **Identifica a plataforma** (ML, Amazon, etc.)
3. **Aplica seu ID de afiliado**
4. **Substitui o link** na mensagem

### Plataformas Suportadas

- ✅ Mercado Livre
- ✅ Amazon
- ✅ Shopee
- ✅ Magazine Luiza
- ✅ Americanas

### Exemplo

**Antes:**
```
Link: https://mercadolivre.com/sec/1hCdJQ
```

**Depois (automático):**
```
Link: https://mercadolivre.com.br/produto?mshops=SEU-ID
```

---

## ⚙️ Configurações Avançadas

### Cadastrar Grupos Fixos

1. Acesse: `http://localhost:5000/afiliados`
2. Login (se necessário)
3. Vá em **Grupos Fixos**
4. Clique **Adicionar Grupo**
5. Cole o ID do grupo WhatsApp
6. Ative o grupo

### Verificar Fila

Acesse: `http://localhost:5000/produtos`
- Ver mensagens agendadas
- Alterar horários
- Cancelar envios

---

## 🐛 Problemas Comuns

### Bot não responde
```bash
# Verificar se está rodando
# Windows: Procure janela "Telegram Bot"
# Linux: ps aux | grep telegram
```

### "Acesso negado"
Seu ID não está em `TELEGRAM_ADMIN_IDS`

### Mensagens não chegam
1. Bot está rodando? ✓
2. Flask está rodando? ✓
3. Webhook configurado? ✓
4. Token correto? ✓

---

## 📞 Teste Rápido

```bash
python test_telegram_integration.py
```

Envia uma mensagem de teste para aprovação.

---

## 💡 Dicas

### Produtividade
- Use **Aprovar Manual** para envio automático
- Use **Enviar Agora** apenas para casos urgentes
- Configure grupos fixos uma vez, esqueça

### Performance
- Links ML: 1ª vez ~10s, depois ~1s (cache)
- Fila: Intervalo padrão 5 min evita spam

### Segurança
- Não compartilhe `FLASK_API_TOKEN`
- Não compartilhe `TELEGRAM_BOT_TOKEN`
- Apenas admins em `TELEGRAM_ADMIN_IDS`

---

## 🎉 Pronto!

Agora você tem:
- ✅ Bot Telegram funcionando
- ✅ Aprovação de mensagens
- ✅ Links de afiliado automáticos
- ✅ Envio inteligente para grupos

**Próximos passos:**
1. Configure o WhatsApp Monitor para usar o webhook
2. Teste com uma mensagem real
3. Aproveite! 🚀
