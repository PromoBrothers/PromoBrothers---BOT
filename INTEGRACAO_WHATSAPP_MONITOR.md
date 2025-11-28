# 🔌 Integração com WhatsApp Monitor

Guia para integrar o Bot Telegram com o WhatsApp Monitor existente.

---

## 📋 Visão Geral

```
WhatsApp Monitor (Node.js)
    ↓ (detecta mensagem)
    ↓ (extrai dados)
    ↓ (envia webhook)
    ↓
Flask API (/telegram/notify-clone)
    ↓ (salva no Supabase)
    ↓ (notifica bot)
    ↓
Bot Telegram
    ↓ (mostra mensagem)
    ↓ (aguarda aprovação)
    ↓
Usuário clica "Aprovar"
    ↓ (aplica afiliados)
    ↓ (envia para grupos)
```

---

## 🛠️ Configuração no WhatsApp Monitor

### 1. Adicionar Variáveis de Ambiente

No arquivo `.env` do WhatsApp Monitor:

```env
# Telegram Approval System
FLASK_API_URL=http://localhost:5000
FLASK_API_TOKEN=seu-token-seguro-aqui
TELEGRAM_APPROVAL_ENABLED=true
```

### 2. Criar Função de Envio

Crie um arquivo `telegram-notifier.js`:

```javascript
const axios = require('axios');

/**
 * Envia mensagem para aprovação no Telegram Bot
 * @param {Object} messageData - Dados da mensagem
 * @returns {Promise<Object>} - Resposta da API
 */
async function notifyTelegramApproval(messageData) {
    try {
        const FLASK_API_URL = process.env.FLASK_API_URL || 'http://localhost:5000';
        const FLASK_API_TOKEN = process.env.FLASK_API_TOKEN;

        if (!process.env.TELEGRAM_APPROVAL_ENABLED) {
            console.log('⚠️ Aprovação via Telegram desabilitada');
            return { success: false, reason: 'disabled' };
        }

        if (!FLASK_API_TOKEN) {
            console.error('❌ FLASK_API_TOKEN não configurado!');
            return { success: false, reason: 'no_token' };
        }

        const response = await axios.post(
            `${FLASK_API_URL}/telegram/notify-clone`,
            {
                mensagem: messageData.text,
                imagem_url: messageData.imageUrl,
                grupo_origem: messageData.groupId,
                grupo_origem_nome: messageData.groupName,
                titulo: messageData.title,
                preco_atual: messageData.price,
                link_produto: messageData.productUrl
            },
            {
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${FLASK_API_TOKEN}`
                },
                timeout: 10000 // 10 segundos
            }
        );

        console.log('✅ Mensagem enviada para aprovação no Telegram');
        return { success: true, data: response.data };

    } catch (error) {
        console.error('❌ Erro ao notificar Telegram:', error.message);
        return { success: false, error: error.message };
    }
}

module.exports = { notifyTelegramApproval };
```

### 3. Integrar no Message Handler

No arquivo principal do WhatsApp Monitor (ex: `index.js`):

```javascript
const { notifyTelegramApproval } = require('./telegram-notifier');

// ... código existente ...

// Quando detectar uma mensagem para clonar
sock.ev.on('messages.upsert', async ({ messages }) => {
    for (const msg of messages) {
        if (!msg.message) continue;

        const text = msg.message.conversation ||
                     msg.message.extendedTextMessage?.text || '';

        const groupMetadata = msg.key.remoteJid.endsWith('@g.us')
            ? await sock.groupMetadata(msg.key.remoteJid)
            : null;

        // Verificar se é uma mensagem de produto
        if (isProductMessage(text)) {
            console.log('🔍 Mensagem de produto detectada');

            // Extrair dados do produto
            const productData = extractProductData(text, msg);

            // Opção 1: Enviar DIRETO para aprovação no Telegram
            const result = await notifyTelegramApproval({
                text: text,
                imageUrl: await downloadImage(msg),
                groupId: msg.key.remoteJid,
                groupName: groupMetadata?.subject || 'Grupo Desconhecido',
                title: productData.title,
                price: productData.price,
                productUrl: productData.url
            });

            if (result.success) {
                console.log('📬 Aguardando aprovação via Telegram...');
            }

            // Opção 2: Enviar para Telegram E processar normalmente
            // (executar ambos em paralelo)
        }
    }
});

/**
 * Verifica se a mensagem contém um produto
 */
function isProductMessage(text) {
    // Verificar se tem link de produto
    const hasProductLink = /mercadolivre|amazon|shopee|magazineluiza/i.test(text);

    // Verificar se tem preço
    const hasPrice = /R\$\s*[\d.,]+/i.test(text);

    return hasProductLink && hasPrice;
}

/**
 * Extrai dados do produto da mensagem
 */
function extractProductData(text, msg) {
    // Extrair título (primeira linha geralmente)
    const lines = text.split('\n').filter(l => l.trim());
    const title = lines[0] || 'Produto';

    // Extrair preço
    const priceMatch = text.match(/R\$\s*([\d.,]+)/i);
    const price = priceMatch ? parseFloat(priceMatch[1].replace(',', '.')) : null;

    // Extrair URL
    const urlMatch = text.match(/(https?:\/\/[^\s]+)/);
    const url = urlMatch ? urlMatch[1] : '';

    return { title, price, url };
}

/**
 * Faz download da imagem da mensagem
 */
async function downloadImage(msg) {
    try {
        if (msg.message.imageMessage) {
            const buffer = await downloadMediaMessage(
                msg,
                'buffer',
                {},
                {
                    logger: console,
                    reuploadRequest: sock.updateMediaMessage
                }
            );

            // Converter para base64
            const base64 = buffer.toString('base64');
            const mimeType = msg.message.imageMessage.mimetype || 'image/jpeg';

            return `data:${mimeType};base64,${base64}`;
        }
        return null;
    } catch (error) {
        console.error('Erro ao baixar imagem:', error);
        return null;
    }
}
```

---

## 🔄 Fluxos Possíveis

### Fluxo 1: Apenas Telegram (Aprovação Manual)

```
Mensagem → WhatsApp Monitor → Telegram Bot → Usuário Aprova → Envio
```

**Vantagens:**
- Controle total sobre o que é enviado
- Evita spam
- Permite edições

**Implementação:**
```javascript
// Sempre enviar para aprovação
await notifyTelegramApproval(productData);
// NÃO processar imediatamente
```

### Fluxo 2: Híbrido (Telegram + Automático)

```
Mensagem → WhatsApp Monitor → [Telegram Bot + Processamento Automático]
```

**Vantagens:**
- Notificação no Telegram para acompanhamento
- Processamento automático não para

**Implementação:**
```javascript
// Enviar para Telegram (sem await)
notifyTelegramApproval(productData).catch(console.error);

// E processar normalmente
processProductMessage(msg);
```

### Fluxo 3: Condicional

```
Mensagem → Verificar Grupo →
    ├─ Grupo VIP: Processamento Automático
    └─ Outros: Aprovação via Telegram
```

**Implementação:**
```javascript
const VIP_GROUPS = ['grupo1@g.us', 'grupo2@g.us'];

if (VIP_GROUPS.includes(msg.key.remoteJid)) {
    // Processar automaticamente
    processProductMessage(msg);
} else {
    // Enviar para aprovação
    await notifyTelegramApproval(productData);
}
```

---

## 📊 Exemplo Completo

### Estrutura do Projeto WhatsApp Monitor

```
whatsapp-monitor/
├── index.js              # Arquivo principal
├── telegram-notifier.js  # Novo: Integração Telegram
├── message-handler.js    # Handler de mensagens
├── .env                  # Configurações
└── package.json
```

### Código Completo - `telegram-notifier.js`

```javascript
const axios = require('axios');
const logger = require('./logger'); // Seu logger existente

class TelegramNotifier {
    constructor() {
        this.apiUrl = process.env.FLASK_API_URL || 'http://localhost:5000';
        this.apiToken = process.env.FLASK_API_TOKEN;
        this.enabled = process.env.TELEGRAM_APPROVAL_ENABLED === 'true';
    }

    /**
     * Verifica se o notificador está configurado
     */
    isConfigured() {
        return this.enabled && this.apiToken;
    }

    /**
     * Envia mensagem para aprovação no Telegram
     */
    async notify(messageData) {
        if (!this.isConfigured()) {
            logger.warn('Telegram notifier não configurado ou desabilitado');
            return { success: false, reason: 'not_configured' };
        }

        try {
            const payload = {
                mensagem: messageData.text,
                imagem_url: messageData.imageUrl,
                grupo_origem: messageData.groupId,
                grupo_origem_nome: messageData.groupName,
                titulo: messageData.title || this.extractTitle(messageData.text),
                preco_atual: messageData.price || this.extractPrice(messageData.text),
                link_produto: messageData.productUrl || this.extractUrl(messageData.text)
            };

            logger.info('📤 Enviando para Telegram:', {
                grupo: messageData.groupName,
                titulo: payload.titulo
            });

            const response = await axios.post(
                `${this.apiUrl}/telegram/notify-clone`,
                payload,
                {
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.apiToken}`
                    },
                    timeout: 10000
                }
            );

            logger.info('✅ Mensagem enviada para Telegram');
            return { success: true, data: response.data };

        } catch (error) {
            logger.error('❌ Erro ao notificar Telegram:', {
                message: error.message,
                status: error.response?.status,
                data: error.response?.data
            });

            return {
                success: false,
                error: error.message,
                status: error.response?.status
            };
        }
    }

    /**
     * Extrai título da mensagem
     */
    extractTitle(text) {
        const lines = text.split('\n').filter(l => l.trim());
        return lines[0]?.substring(0, 100) || 'Produto';
    }

    /**
     * Extrai preço da mensagem
     */
    extractPrice(text) {
        const match = text.match(/R\$\s*([\d.,]+)/i);
        if (match) {
            return parseFloat(match[1].replace(/\./g, '').replace(',', '.'));
        }
        return null;
    }

    /**
     * Extrai URL da mensagem
     */
    extractUrl(text) {
        const match = text.match(/(https?:\/\/[^\s]+)/);
        return match ? match[1] : '';
    }
}

module.exports = new TelegramNotifier();
```

### Uso no Message Handler

```javascript
const telegramNotifier = require('./telegram-notifier');

async function handleProductMessage(msg, sock) {
    try {
        const messageData = await parseMessage(msg, sock);

        // Enviar para aprovação no Telegram
        const result = await telegramNotifier.notify(messageData);

        if (result.success) {
            console.log('✅ Mensagem enviada para aprovação');
            // Opcional: Marcar mensagem como "aguardando aprovação"
        } else {
            console.log('⚠️ Falha ao enviar para Telegram, processando normalmente');
            // Fallback: processar automaticamente
            await processAutomatically(messageData);
        }

    } catch (error) {
        console.error('Erro ao processar mensagem:', error);
    }
}
```

---

## ✅ Checklist de Integração

### Pré-requisitos
- [ ] WhatsApp Monitor funcionando
- [ ] Flask API rodando
- [ ] Bot Telegram configurado
- [ ] Tabela criada no Supabase

### Configuração
- [ ] Adicionar `FLASK_API_URL` no `.env`
- [ ] Adicionar `FLASK_API_TOKEN` no `.env`
- [ ] Adicionar `TELEGRAM_APPROVAL_ENABLED=true`
- [ ] Instalar `axios` se necessário: `npm install axios`

### Código
- [ ] Criar arquivo `telegram-notifier.js`
- [ ] Integrar no message handler
- [ ] Testar com mensagem real

### Testes
- [ ] Enviar mensagem de teste
- [ ] Verificar se chega no Telegram
- [ ] Aprovar mensagem
- [ ] Verificar se envia para grupos

---

## 🧪 Teste de Integração

### Teste Manual

1. **Enviar mensagem no grupo WhatsApp**:
```
🔥 PROMOÇÃO!

Notebook Gamer
R$ 3.499,00

https://mercadolivre.com.br/produto
```

2. **Verificar logs do WhatsApp Monitor**:
```
🔍 Mensagem de produto detectada
📤 Enviando para Telegram: Notebook Gamer
✅ Mensagem enviada para Telegram
```

3. **Verificar Telegram**:
- Bot deve enviar notificação
- Botões devem aparecer
- Dados devem estar corretos

### Teste Automatizado

```javascript
// test-telegram-integration.js
const telegramNotifier = require('./telegram-notifier');

async function test() {
    const result = await telegramNotifier.notify({
        text: 'Teste de produto\nR$ 99,90\nhttps://mercadolivre.com.br/teste',
        imageUrl: null,
        groupId: 'teste@g.us',
        groupName: 'Grupo de Teste',
        title: 'Produto de Teste',
        price: 99.90,
        productUrl: 'https://mercadolivre.com.br/teste'
    });

    console.log('Resultado:', result);
}

test();
```

---

## 🐛 Troubleshooting

### Erro: "Não autorizado"
```javascript
// Verificar token
console.log('Token:', process.env.FLASK_API_TOKEN);
```

### Erro: "Connection refused"
```javascript
// Verificar se Flask está rodando
// Acessar: http://localhost:5000
```

### Mensagens não aparecem no Telegram
1. Verificar logs do WhatsApp Monitor
2. Verificar logs do Flask
3. Verificar se bot está rodando

---

## 📝 Notas Importantes

- ⚠️ **Token**: Nunca commite o `FLASK_API_TOKEN` no Git
- ⚠️ **Performance**: Webhook não deve bloquear o WhatsApp Monitor
- ⚠️ **Fallback**: Sempre ter um plano B se o Telegram falhar
- ⚠️ **Rate Limit**: Evitar enviar muitas mensagens ao mesmo tempo

---

## 🎉 Pronto!

Agora seu WhatsApp Monitor está integrado com o Bot Telegram!

**Próximos passos:**
1. Teste com mensagens reais
2. Ajuste os filtros de detecção
3. Configure grupos VIP se necessário
4. Monitore os logs

**Fluxo completo funcionando:**
```
WhatsApp → Monitor → Telegram → Você Aprova → Grupos Fixos
```
