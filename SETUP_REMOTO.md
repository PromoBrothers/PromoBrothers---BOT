# 🌐 Setup para Aprovação Remota (Trabalho/Casa)

## ✨ Como Funciona

Você configurou o sistema **UMA VEZ em casa**, e pode aprovar mensagens de **QUALQUER LUGAR**:
- 📱 Celular no trabalho
- 💻 Computador no trabalho
- 🏃 Na rua (4G)
- 🏠 Em casa

## 🏠 CONFIGURAÇÃO EM CASA (Uma Vez)

### Passo 1: Instalar ngrok

**Opção A: Download**
1. Acesse: https://ngrok.com/download
2. Baixe e extraia para `C:\ngrok`

**Opção B: Chocolatey**
```powershell
choco install ngrok
```

### Passo 2: Criar Conta ngrok (Grátis)

1. Acesse: https://dashboard.ngrok.com/signup
2. Crie conta grátis
3. Copie o **authtoken**
4. Execute:
```bash
ngrok config add-authtoken SEU_TOKEN_AQUI
```

### Passo 3: Iniciar ngrok

```bash
ngrok http 5001
```

**IMPORTANTE:** Copie a URL HTTPS
```
Forwarding  https://abc123def456.ngrok.io -> http://localhost:5001
```

### Passo 4: Configurar .env

Edite `.env` e adicione:
```env
TELEGRAM_WEBHOOK_URL=https://abc123def456.ngrok.io
```

### Passo 5: Iniciar Bot

```bash
python telegram_bot_webhook.py
```

**OU** clique: `START_TELEGRAM_BOT_WEBHOOK.bat`

### Passo 6: Testar Localmente

No Telegram (celular/computador):
1. Procure: **@PBrothersBot**
2. Envie: `/start`
3. Deve responder imediatamente

## 💼 USO NO TRABALHO

### No Celular/Computador do Trabalho:

1. **Abra o Telegram** (qualquer dispositivo)
2. **Converse com @PBrothersBot**

Quando chegar uma mensagem para aprovar, você verá:

```
📱 *iPhone 13 Pro Max*

Smartphone Apple iPhone 13 Pro Max 256GB
Tela Super Retina XDR de 6.7"

💰 R$ 4.999,00
🔗 Ver produto

📱 Origem: Grupo Tech

[✅ Aprovar] [🗑️ Excluir]
```

3. **Clique em ✅ Aprovar** ou **🗑️ Excluir**
4. Pronto! Sistema em casa processa automaticamente

### Comandos Úteis:

```
/pendentes - Ver todas mensagens aguardando
/stats - Estatísticas (quantas pendentes/aprovadas)
/fila - Ver fila de envio
```

## ⚙️ MANTER SISTEMA RODANDO 24/7

### Solução 1: Computador Ligado (Grátis)

**Em casa, deixe rodando:**

**Terminal 1 (ngrok):**
```bash
ngrok http 5001
```

**Terminal 2 (Bot):**
```bash
python telegram_bot_webhook.py
```

**Vantagens:**
- ✅ 100% grátis
- ✅ Total controle

**Desvantagens:**
- ❌ Computador precisa ficar ligado
- ❌ URL ngrok muda se reiniciar (plano free)
- ❌ Gasto de energia

### Solução 2: ngrok Pro ($10/mês)

**Vantagens:**
- ✅ URL fixa (não muda nunca)
- ✅ Mais rápido
- ✅ Mais confiável
- ✅ Configuração automática

**Como fazer:**
1. Upgrade para Pro: https://ngrok.com/pricing
2. Configure domínio fixo:
```bash
ngrok http 5001 --domain=seu-dominio.ngrok.io
```
3. Adicione no .env uma única vez:
```env
TELEGRAM_WEBHOOK_URL=https://seu-dominio.ngrok.io
```

### Solução 3: Servidor VPS (Melhor para 24/7)

**Opções:**
- **DigitalOcean**: $5/mês
- **AWS EC2**: Free tier (12 meses)
- **Google Cloud**: $300 crédito inicial
- **Heroku**: Grátis (com limitações)

**Vantagens:**
- ✅ Online 24/7
- ✅ Não precisa ngrok
- ✅ Domínio fixo
- ✅ Não gasta energia em casa

**Como fazer:**
1. Criar servidor Linux
2. Instalar Python
3. Clonar projeto
4. Configurar webhook direto (sem ngrok)

## 🔄 ATUALIZAR URL DO NGROK (Plano Free)

Toda vez que reiniciar o ngrok (plano free), a URL muda:

1. **Copiar nova URL** do ngrok
2. **Editar .env**:
```env
TELEGRAM_WEBHOOK_URL=https://NOVA_URL.ngrok.io
```
3. **Reiniciar bot**:
```bash
# Ctrl+C no bot
python telegram_bot_webhook.py
```

**Dica:** Use ngrok Pro para URL fixa!

## 📱 INSTALAÇÃO TELEGRAM (Se Não Tiver)

### Celular:
- **Android**: Google Play Store → "Telegram"
- **iPhone**: App Store → "Telegram"

### Computador:
- **Windows/Mac/Linux**: https://desktop.telegram.org/

## ✅ CHECKLIST DE FUNCIONAMENTO

Antes de ir trabalhar, verifique:

- [ ] ngrok está rodando (`ngrok http 5001`)
- [ ] Bot está rodando (`python telegram_bot_webhook.py`)
- [ ] Flask está rodando (`python run.py`) - porta 5000
- [ ] Bot responde no Telegram (`/start`)
- [ ] Teste de mensagem funciona

## 🧪 TESTE REMOTO

Para testar se funciona remotamente:

1. **Em casa:** Deixe tudo rodando
2. **Saia de casa** (use 4G no celular)
3. **Abra Telegram** no celular
4. **Envie `/pendentes`** para @PBrothersBot
5. **Deve listar** mensagens (ou "não há pendentes")

Se funcionar, funcionará no trabalho também! 🎉

## 🔔 NOTIFICAÇÕES

O Telegram envia notificações push automaticamente:
- ✅ Som
- ✅ Vibração
- ✅ Badge no ícone
- ✅ Preview da mensagem

Configure em: **Telegram → Configurações → Notificações**

## 💡 DICAS

### Produtividade:
- Use `/pendentes` ao chegar no trabalho
- Configure notificações para não perder mensagens
- Aprove durante intervalos

### Segurança:
- Só você (ID configurado) pode usar o bot
- Mensagens não ficam públicas
- Bot não envia spam

### Economia:
- Plano Free do ngrok funciona bem
- Upgrade só se precisar URL fixa
- Computador em casa consome ~100W

## 🆘 TROUBLESHOOTING

### Bot não responde no trabalho:
1. Verifique se ngrok está rodando em casa
2. Teste: http://localhost:4040 (interface ngrok)
3. Verifique se bot está rodando

### "URL inválida" ao configurar webhook:
- Use URL **HTTPS** (não HTTP)
- Verifique se não tem espaços extras no .env

### Mensagens não chegam:
1. Verifique WhatsApp Monitor está rodando
2. Teste: `python test_telegram_integration.py`
3. Veja tabela no Supabase

---

## 🎯 RESUMO

**Setup em casa (uma vez):**
1. Instalar ngrok
2. Rodar ngrok + bot
3. Testar com /start

**Uso no trabalho (sempre):**
1. Abrir Telegram
2. Receber notificações
3. Aprovar/excluir com 1 clique

**Simples assim!** 🚀
