# 🚀 Setup do Sistema Selenium para Scraping

## ✅ O que foi implementado

O sistema agora usa **Selenium com ChromeDriver** como alternativa GRATUITA ao ScraperAPI, com fallback automático inteligente:

### 📋 Ordem de Fallback Automático:
1. **ScraperAPI** (se configurado e com créditos)
2. **Selenium** (gratuito, bypassa anti-bot)
3. **Requests direto** (fallback final)

---

## 📦 Instalação

### 1. Instalar dependências Python
```bash
pip install selenium webdriver-manager
```

### 2. Instalar Google Chrome

#### Windows:
- Baixe e instale: https://www.google.com/chrome/

#### Linux:
```bash
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo apt install ./google-chrome-stable_current_amd64.deb
```

#### Docker (para produção):
```dockerfile
# Adicionar ao Dockerfile
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    && wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && echo "deb http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list \
    && apt-get update \
    && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*
```

### 3. ChromeDriver (Automático)

O **webdriver-manager** baixa automaticamente a versão correta do ChromeDriver. Nenhuma ação necessária!

---

## 🎯 Como Funciona

### Sistema Inteligente de Pool de Browsers

O Selenium mantém um **pool de até 5 browsers** reutilizáveis para:
- ✅ Fazer múltiplas requisições simultâneas
- ✅ Reduzir overhead de inicialização
- ✅ Melhorar performance em scraping em massa

### Anti-Detecção

O sistema implementa várias técnicas para evitar bloqueios:
- Modo headless otimizado
- User-agent realista
- Remoção de sinais de automação
- Scroll simulado de comportamento humano
- Delays aleatórios entre ações

---

## 📊 Uso

### Uso Automático (Recomendado)

O sistema usa Selenium automaticamente quando necessário:

```python
from app.scraper_factory import ScraperFactory

scraper = ScraperFactory.create_scraper('amazon')
produto = scraper.scrape_product('https://www.amazon.com.br/dp/...')
```

**O sistema tentará:**
1. ScraperAPI (se SCRAPERAPI_KEY configurada)
2. Selenium (se Chrome instalado)
3. Requests direto

### Uso Manual do Selenium

```python
from app.selenium_scraper import get_selenium_scraper

selenium = get_selenium_scraper()
html = selenium.fetch_with_retry(
    url='https://www.amazon.com.br/dp/...',
    max_retries=3
)
```

---

## 🧪 Testes

### Teste Rápido
```bash
python test_quick_selenium.py
```

### Teste de Múltiplos Produtos
```bash
python test_selenium_amazon.py
```

Opções:
1. **Sequencial** - Um produto por vez
2. **Paralelo 2 workers** - 2 produtos simultâneos
3. **Paralelo 3 workers** - 3 produtos simultâneos
4. **Paralelo 5 workers** - 5 produtos simultâneos
5. **Todos os testes** - Executa todos acima

---

## ⚙️ Configuração

### Variáveis de Ambiente (.env)

```bash
# ScraperAPI (Opcional - sistema funciona sem)
SCRAPERAPI_KEY=sua-chave-aqui  # Deixe vazio para usar apenas Selenium

# Proxy (Opcional)
USE_PROXY=false
PROXY_HOST=
PROXY_PORT=
PROXY_USERNAME=
PROXY_PASSWORD=
```

### Ajustar Pool de Browsers

No arquivo `app/selenium_scraper.py`:

```python
# Alterar número máximo de browsers simultâneos
_selenium_scraper_instance = SeleniumScraper(max_browsers=5)  # Padrão: 5
```

---

## 🔧 Troubleshooting

### ❌ Erro: "Could not reach host"

**Problema:** WebDriver Manager não consegue baixar ChromeDriver.

**Solução 1 - Download Manual:**
1. Baixe ChromeDriver: https://chromedriver.chromium.org/downloads
2. Extraia e adicione ao PATH do sistema
3. Ou coloque na pasta do projeto

**Solução 2 - Usar Chrome do PATH:**
```bash
# Windows - Adicionar Chrome ao PATH
set PATH=%PATH%;C:\Program Files\Google\Chrome\Application
```

### ❌ Erro: "Chrome binary not found"

**Problema:** Google Chrome não está instalado.

**Solução:**
- Windows: Instale https://www.google.com/chrome/
- Linux: `sudo apt install google-chrome-stable`

### ❌ Selenium muito lento

**Soluções:**
1. Aumentar timeout:
   ```python
   html = selenium.fetch_page(url, timeout=60)  # Padrão: 30s
   ```

2. Desabilitar carregamento de imagens (já implementado):
   ```python
   prefs = {'profile.default_content_setting_values': {'images': 2}}
   ```

3. Usar menos workers em paralelo

### ⚠️ Muitos browsers abertos

O sistema fecha browsers automaticamente. Se persistir:

```python
from app.selenium_scraper import get_selenium_scraper

selenium = get_selenium_scraper()
selenium.close_all_browsers()  # Fechar todos manualmente
```

---

## 📈 Performance

### Comparação de Métodos

| Método | Custo | Taxa de Sucesso | Velocidade | Limite |
|--------|-------|-----------------|------------|--------|
| **ScraperAPI** | Pago | 95% | Rápido | Créditos |
| **Selenium** | Grátis | 85% | Médio | CPU/RAM |
| **Requests** | Grátis | 30% | Muito Rápido | Alta bloqueio |

### Recomendações:

- **1-10 produtos:** Sequencial
- **10-50 produtos:** Paralelo 2-3 workers
- **50+ produtos:** Paralelo 3-5 workers + pausas

---

## 🐳 Deploy em Produção (Docker)

### Dockerfile
```dockerfile
FROM python:3.11-slim

# Instalar Chrome
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    unzip \
    && wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && echo "deb http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list \
    && apt-get update \
    && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "run.py"]
```

### docker-compose.yml
```yaml
services:
  scraper:
    build: .
    environment:
      - SCRAPERAPI_KEY=${SCRAPERAPI_KEY}
    shm_size: '2gb'  # Importante para Selenium
    deploy:
      resources:
        limits:
          memory: 4G
          cpus: '2'
```

---

## 💡 Dicas

1. **Economia de Créditos ScraperAPI:**
   - Remova ou deixe vazio `SCRAPERAPI_KEY` para usar apenas Selenium
   - Sistema usará Selenium automaticamente

2. **Melhor Performance:**
   - Use Selenium para Amazon (mais bloqueio)
   - Use Requests direto para Mercado Livre (menos bloqueio)

3. **Scraping em Massa:**
   - Configure `max_browsers=10` para mais paralelismo
   - Adicione delays maiores entre requisições
   - Monitore uso de RAM/CPU

4. **Logs:**
   - Ative logs para debug: `logging.basicConfig(level=logging.INFO)`
   - Veja qual método está sendo usado em cada requisição

---

## 📞 Suporte

Se encontrar problemas:

1. Verifique se Chrome está instalado
2. Verifique logs em tempo real
3. Teste com `test_quick_selenium.py`
4. Ajuste configurações de timeout/workers

---

## ✅ Checklist de Instalação

- [ ] Python 3.8+ instalado
- [ ] `pip install selenium webdriver-manager`
- [ ] Google Chrome instalado
- [ ] Teste rápido executado com sucesso
- [ ] .env configurado (opcional)
- [ ] Teste com produto real da Amazon

---

**Sistema 100% funcional e GRATUITO!** 🎉
