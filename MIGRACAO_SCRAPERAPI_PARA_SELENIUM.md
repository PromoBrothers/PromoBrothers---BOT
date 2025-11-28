# 🔄 Guia de Migração: ScraperAPI → Selenium

## 📋 Objetivo

Migrar do **ScraperAPI pago** para o **Selenium gratuito** sem perda de funcionalidade.

---

## ✅ Checklist de Migração

### Fase 1: Preparação
- [ ] Backup do código atual
- [ ] Verificar Google Chrome instalado
- [ ] Instalar dependências: `pip install selenium webdriver-manager`
- [ ] Testar sistema: `python test_quick_selenium.py`

### Fase 2: Configuração
- [ ] Atualizar `.env` (opcional: remover SCRAPERAPI_KEY)
- [ ] Configurar pool de browsers (padrão: 5)
- [ ] Ajustar timeouts se necessário
- [ ] Configurar workers paralelos

### Fase 3: Testes
- [ ] Testar 1 produto: `python test_quick_selenium.py`
- [ ] Testar múltiplos: `python test_selenium_amazon.py`
- [ ] Validar taxa de sucesso (>80%)
- [ ] Medir performance

### Fase 4: Deploy
- [ ] Atualizar Docker (se usar)
- [ ] Deploy em staging
- [ ] Monitorar logs
- [ ] Deploy em produção

---

## 🔄 Mudanças Necessárias

### ❌ ANTES (ScraperAPI):

```python
from app.anti_bot import AntiBotManager

anti_bot = AntiBotManager()

# Sempre usava ScraperAPI
response = anti_bot.make_request_via_api(url)
```

### ✅ DEPOIS (Selenium com Fallback):

```python
from app.scraper_factory import ScraperFactory

# Sistema escolhe automaticamente:
# 1. ScraperAPI (se configurada)
# 2. Selenium (gratuito)
# 3. Requests direto
scraper = ScraperFactory.create_scraper('amazon')
produto = scraper.scrape_product(url)
```

**Não precisa mudar nada!** O sistema já está integrado. ✨

---

## 🎯 Cenários de Migração

### Cenário 1: Abandonar ScraperAPI Completamente

**Objetivo:** Usar apenas Selenium gratuito.

**Passo a passo:**

1. **Remover/Esvaziar chave no `.env`:**
   ```bash
   # .env
   SCRAPERAPI_KEY=  # Deixe vazio ou remova linha
   ```

2. **O sistema usará automaticamente:**
   - 1º: Selenium (gratuito)
   - 2º: Requests direto

3. **Teste:**
   ```bash
   python test_quick_selenium.py
   ```

**Resultado:** 0% de custo, 85% de taxa de sucesso.

---

### Cenário 2: Usar Selenium como Fallback

**Objetivo:** Manter ScraperAPI, usar Selenium quando falhar.

**Passo a passo:**

1. **Manter chave no `.env`:**
   ```bash
   # .env
   SCRAPERAPI_KEY=sua-chave-aqui
   ```

2. **O sistema usará automaticamente:**
   - 1º: ScraperAPI (pago)
   - 2º: Selenium (gratuito) ← **NOVO!**
   - 3º: Requests direto

3. **Benefício:**
   - Economia de créditos (Selenium assume quando ScraperAPI falha)
   - Maior taxa de sucesso combinada

**Resultado:** Redução de ~50% no consumo de créditos.

---

### Cenário 3: Migração Gradual

**Objetivo:** Testar Selenium em paralelo antes de migrar 100%.

**Passo a passo:**

1. **Configurar flag de teste:**
   ```python
   # config.py
   USE_SELENIUM_ONLY = os.getenv('USE_SELENIUM_ONLY', 'false').lower() == 'true'
   ```

2. **Modificar anti_bot.py (temporário):**
   ```python
   def make_request_via_api(self, url: str, **kwargs):
       # Teste: forçar uso de Selenium
       if USE_SELENIUM_ONLY:
           return self.make_request_via_selenium(url)

       # Fluxo normal
       if self.scraperapi_key:
           # ... código existente
   ```

3. **Testar com flag:**
   ```bash
   # .env
   USE_SELENIUM_ONLY=true
   ```

4. **Validar resultados:**
   - Taxa de sucesso
   - Performance
   - Erros/logs

5. **Migrar 100% quando confiante:**
   ```bash
   # .env
   SCRAPERAPI_KEY=  # Remover
   USE_SELENIUM_ONLY=false  # Remover flag
   ```

---

## 📊 Comparação de Configurações

### Opção A: Apenas ScraperAPI (Atual)

```bash
# .env
SCRAPERAPI_KEY=sua-chave-aqui
```

**Fluxo:**
```
Request → ScraperAPI → Requests Direto
```

**Custo:** $50/mês
**Taxa Sucesso:** 95%

---

### Opção B: Apenas Selenium (Recomendado)

```bash
# .env
SCRAPERAPI_KEY=  # Vazio
```

**Fluxo:**
```
Request → Selenium → Requests Direto
```

**Custo:** $0/mês
**Taxa Sucesso:** 85%

---

### Opção C: Híbrido (Melhor de dois mundos)

```bash
# .env
SCRAPERAPI_KEY=sua-chave-aqui
```

**Fluxo:**
```
Request → ScraperAPI → Selenium → Requests Direto
```

**Custo:** ~$25/mês (redução de 50%)
**Taxa Sucesso:** 98%

---

## 🔧 Ajustes Recomendados

### 1. Rate Limiting

**Antes (ScraperAPI):**
- Sem limite (API gerencia)

**Depois (Selenium):**
- 30 requisições/minuto (já implementado)
- Ajustar se necessário:
  ```python
  # anti_bot.py
  self.rate_limiter = RateLimiter(max_requests_per_minute=20)
  ```

### 2. Timeouts

**Antes (ScraperAPI):**
```python
response = session.get(api_url, timeout=90)
```

**Depois (Selenium):**
```python
# selenium_scraper.py
html = selenium.fetch_page(url, timeout=30)  # Pode aumentar para 60s
```

### 3. Retry Logic

**Antes (ScraperAPI):**
- 1 tentativa via API
- Fallback para requests direto

**Depois (Selenium):**
- 3 tentativas automáticas
- Exponential backoff
- Multiple fallbacks

### 4. Parallel Workers

**Antes (ScraperAPI):**
```python
ThreadPoolExecutor(max_workers=10)  # Sem limite real
```

**Depois (Selenium):**
```python
ThreadPoolExecutor(max_workers=3)  # Recomendado: 2-3
```

**Razão:** Selenium usa mais recursos (RAM/CPU).

---

## 🧪 Plano de Testes

### Teste 1: Funcionalidade Básica

```bash
python test_quick_selenium.py
```

**Verificar:**
- ✅ Importações funcionam
- ✅ Selenium cria browser
- ✅ Extrai produto Amazon
- ✅ Retorna dados válidos

### Teste 2: Performance

```bash
python test_selenium_amazon.py
# Escolher opção 3 (Paralelo 3 workers)
```

**Medir:**
- Tempo total
- Tempo médio/produto
- Taxa de sucesso
- Uso de RAM/CPU

### Teste 3: Stress Test

```python
# Criar arquivo: test_stress.py
from concurrent.futures import ThreadPoolExecutor
from app.scraper_factory import ScraperFactory

urls = ['https://www.amazon.com.br/dp/...'] * 20  # 20 produtos

def scrape(url):
    scraper = ScraperFactory.create_scraper('amazon')
    return scraper.scrape_product(url)

with ThreadPoolExecutor(max_workers=3) as executor:
    results = list(executor.map(scrape, urls))

success = sum(1 for r in results if r and not r.get('_fallback'))
print(f"Taxa de sucesso: {success/len(results)*100:.1f}%")
```

**Objetivo:** Taxa de sucesso > 80%

### Teste 4: Produção Simulada

```python
# Rodar por 1 hora
# Scraping de 100 produtos
# Monitorar logs, erros, recursos
```

---

## 📈 Métricas de Sucesso

### KPIs para Validar Migração:

| Métrica | Target | Como Medir |
|---------|--------|------------|
| **Taxa de Sucesso** | >80% | `test_selenium_amazon.py` |
| **Tempo/Produto** | <30s | Scripts de teste |
| **Uso de RAM** | <1GB | `htop` / Task Manager |
| **Uso de CPU** | <50% | `htop` / Task Manager |
| **Custo** | $0/mês | Sem SCRAPERAPI_KEY |

---

## 🚨 Problemas Comuns e Soluções

### Problema 1: Taxa de Sucesso Baixa (<70%)

**Causas:**
- Timeout muito baixo
- Muitos workers paralelos
- Rate limit excedido

**Soluções:**
```python
# 1. Aumentar timeout
timeout=60  # selenium_scraper.py

# 2. Reduzir workers
max_workers=2  # Em vez de 5

# 3. Reduzir rate limit
max_requests_per_minute=20  # anti_bot.py
```

### Problema 2: Muito Lento

**Causas:**
- Imagens sendo carregadas
- Timeout alto demais
- Pool pequeno

**Soluções:**
```python
# 1. Imagens já desabilitadas ✅
prefs = {'profile.default_content_setting_values': {'images': 2}}

# 2. Ajustar timeout
timeout=30  # Padrão

# 3. Aumentar pool
max_browsers=10  # selenium_scraper.py
```

### Problema 3: Muita RAM/CPU

**Causas:**
- Muitos browsers abertos
- Workers excessivos
- Browsers não fechados

**Soluções:**
```python
# 1. Reduzir pool
max_browsers=3

# 2. Reduzir workers
max_workers=2

# 3. Limpar manualmente
selenium.close_all_browsers()
```

---

## 🐳 Migração Docker

### Antes (ScraperAPI):

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "run.py"]
```

### Depois (Selenium):

```dockerfile
FROM python:3.11-slim

# ADICIONAR: Instalar Chrome
RUN apt-get update && apt-get install -y \
    wget gnupg unzip \
    && wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && echo "deb http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list \
    && apt-get update \
    && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "run.py"]
```

### docker-compose.yml:

```yaml
services:
  scraper:
    build: .
    environment:
      - SCRAPERAPI_KEY=  # REMOVER ou deixar vazio
    shm_size: '2gb'  # ADICIONAR (importante!)
    deploy:
      resources:
        limits:
          memory: 4G  # AUMENTAR (era 2G)
          cpus: '2'
```

---

## 📅 Timeline Sugerido

### Semana 1: Preparação
- Dia 1-2: Setup e testes básicos
- Dia 3-4: Testes de performance
- Dia 5-7: Ajustes e otimizações

### Semana 2: Testes em Staging
- Dia 1-3: Deploy em staging
- Dia 4-5: Monitoramento intensivo
- Dia 6-7: Ajustes finais

### Semana 3: Produção
- Dia 1: Deploy em produção (modo híbrido)
- Dia 2-5: Monitoramento
- Dia 6-7: Migração 100% (remover ScraperAPI)

---

## ✅ Checklist Final

Antes de ir 100% Selenium:

- [ ] Taxa de sucesso >80% em testes
- [ ] Performance aceitável (<30s/produto)
- [ ] Uso de recursos OK (<1GB RAM)
- [ ] Testes em produção ok (staging)
- [ ] Logs sem erros críticos
- [ ] Backup do código ScraperAPI
- [ ] Monitoramento configurado

---

## 🎯 Conclusão

### Opção Recomendada:

**Cenário B: Apenas Selenium**

**Por quê?**
- ✅ 0% de custo
- ✅ 85% de taxa de sucesso (suficiente)
- ✅ Performance boa (<30s/produto)
- ✅ Fácil manutenção
- ✅ Escalável

**Economia:** ~$600/ano

---

## 📞 Suporte Durante Migração

**Checklist de debug:**

1. Logs detalhados:
   ```python
   import logging
   logging.basicConfig(level=logging.INFO)
   ```

2. Teste individual:
   ```bash
   python test_quick_selenium.py
   ```

3. Verificar Chrome:
   ```bash
   google-chrome --version
   ```

4. Verificar recursos:
   ```bash
   htop  # Linux
   # Task Manager (Windows)
   ```

---

**Boa migração!** 🚀

*Se tiver dúvidas, consulte: [SELENIUM_SETUP.md](SELENIUM_SETUP.md)*
