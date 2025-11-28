# 🚀 Guia: Bot Telegram com Webhook via ngrok

## 📋 Passo a Passo (5 minutos)

### 1️⃣ Baixar e Instalar ngrok

1. Acesse: **https://ngrok.com/download**
2. Baixe a versão para Windows
3. Extraia o arquivo `ngrok.exe` para uma pasta (ex: `C:\ngrok`)

**OU** use Chocolatey (se tiver instalado):
```powershell
choco install ngrok
```

### 2️⃣ Criar Conta no ngrok (Opcional mas recomendado)

1. Acesse: **https://dashboard.ngrok.com/signup**
2. Crie uma conta grátis
3. Copie seu **Authtoken** do dashboard
4. Execute:
   ```bash
   ngrok config add-authtoken SEU_TOKEN_AQUI
   ```

### 3️⃣ Iniciar o Túnel ngrok

Abra um **CMD ou PowerShell** e execute:

```bash
ngrok http 5001
```

Você verá algo assim:
```
ngrok

Session Status    online
Account           seu@email.com (Plan: Free)
Version           3.x.x
Region            United States (us)
Latency           50ms
Web Interface     http://127.0.0.1:4040
Forwarding        https://abc123def456.ngrok.io -> http://localhost:5001

Connections       ttl     opn     rt1     rt5     p50     p90
                  0       0       0.00    0.00    0.00    0.00
```

**IMPORTANTE:** Copie a URL **HTTPS** (ex: `https://abc123def456.ngrok.io`)

### 4️⃣ Configurar a URL no .env

Edite o arquivo `.env` e adicione:

```env
TELEGRAM_WEBHOOK_URL=https://abc123def456.ngrok.io
```

**⚠️ ATENÇÃO:** Substitua `abc123def456.ngrok.io` pela **SUA URL** do ngrok!

### 5️⃣ Iniciar o Bot

Em outro terminal (deixe o ngrok rodando no primeiro), execute:

```bash
python telegram_bot_webhook.py
```

Você verá:
```
============================================================
🤖 Bot Telegram - Promo Brothers (Webhook)
============================================================
Token: 8454460638...
Admins: [6503118654]

🔗 Webhook URL: https://abc123def456.ngrok.io

🚀 Configurando webhook...
✅ Webhook configurado com sucesso!

📡 Bot rodando em modo webhook
   Porta: 5001
   Endpoint: /8454460638:AAFGEUY0q65Gyd1umE3pd14_RfBT3zyrb4g

   Pressione Ctrl+C para parar
```

### 6️⃣ Testar no Telegram

1. Abra o Telegram
2. Procure por: **@PBrothersBot**
3. Envie: `/start`
4. Deve responder instantaneamente!

## ✅ Comandos Disponíveis

```
/start - Iniciar bot
/pendentes - Ver mensagens aguardando aprovação
/fila - Ver fila de envio
/stats - Estatísticas
/help - Ajuda
```

## 🔧 Troubleshooting

### Problema: ngrok não é reconhecido como comando
**Solução:** Adicione a pasta do ngrok ao PATH ou execute direto:
```bash
C:\ngrok\ngrok.exe http 5001
```

### Problema: Webhook retorna erro 404
**Solução:** Verifique se:
1. O ngrok está rodando
2. A URL no `.env` está correta
3. O bot está rodando na porta 5001

### Problema: Bot não responde
**Solução:**
1. Verifique os logs do bot
2. Acesse: http://localhost:4040 (interface do ngrok)
3. Veja as requisições recebidas

### Problema: "URL inválida" ao configurar webhook
**Solução:** Certifique-se de usar a URL **HTTPS** do ngrok (não HTTP)

## 📝 Notas Importantes

### ⚠️ ngrok Free Plan

- ✅ **Grátis para sempre**
- ✅ **HTTPS incluído**
- ❌ **URL muda a cada reinício** (precisa atualizar .env)
- ❌ **Limite de conexões simultâneas**

### 🔄 Renovar URL

Toda vez que reiniciar o ngrok, a URL muda. Você precisa:

1. Copiar a nova URL do ngrok
2. Atualizar `.env`:
   ```env
   TELEGRAM_WEBHOOK_URL=https://NOVA_URL.ngrok.io
   ```
3. Reiniciar o bot (Ctrl+C e executar novamente)

### 💡 Dica: Manter URL Fixa

Para ter uma URL fixa:

**Opção 1:** Upgrade para ngrok Pro ($10/mês)
- URL personalizada e fixa
- Mais conexões

**Opção 2:** Usar alternativas gratuitas:
- **localtunnel**: `npm install -g localtunnel`
- **serveo**: `ssh -R 80:localhost:5001 serveo.net`

## 🎯 Workflow Completo

### Terminal 1 (ngrok):
```bash
ngrok http 5001
# Copiar URL HTTPS
```

### Terminal 2 (Bot):
```bash
# Atualizar .env com URL do ngrok
python telegram_bot_webhook.py
```

### Terminal 3 (Flask - Opcional):
```bash
python run.py
```

## ✨ Pronto!

Agora seu bot está funcionando via webhook e contorna o bloqueio do firewall! 🎉

Todas as mensagens do WhatsApp Monitor chegarão automaticamente no Telegram para aprovação.
