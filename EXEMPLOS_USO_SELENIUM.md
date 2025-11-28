# 📚 Exemplos Práticos - Sistema Selenium

## 🎯 Casos de Uso Reais

---

## 1. Scraping Simples (1 Produto)

### Exemplo Básico:

```python
from app.scraper_factory import ScraperFactory

# Criar scraper Amazon
scraper = ScraperFactory.create_scraper('amazon')

# Fazer scraping de um produto
url = 'https://www.amazon.com.br/dp/B0DFQCWQDR'
produto = scraper.scrape_product(url)

# Exibir resultado
if produto:
    print(f"Título: {produto['titulo']}")
    print(f"Preço: {produto['preco_atual']}")
    print(f"Imagem: {produto['imagem']}")
    print(f"Link Afiliado: {produto['afiliado_link']}")
else:
    print("❌ Falha ao extrair produto")
```

---

## 2. Scraping de Lista de URLs

### Exemplo Sequencial:

```python
from app.scraper_factory import ScraperFactory
import time

# Lista de URLs
urls = [
    'https://www.amazon.com.br/dp/B0DFQCWQDR',
    'https://www.amazon.com.br/dp/B0DFQH2YD3',
    'https://www.amazon.com.br/dp/B0DFQBVL87',
]

scraper = ScraperFactory.create_scraper('amazon')
produtos = []

for i, url in enumerate(urls, 1):
    print(f"[{i}/{len(urls)}] Processando: {url}")

    produto = scraper.scrape_product(url)
    if produto and not produto.get('_fallback'):
        produtos.append(produto)
        print(f"✅ Sucesso: {produto['titulo'][:50]}")
    else:
        print(f"❌ Falhou")

    # Delay entre requisições
    time.sleep(3)

print(f"\n✅ Total de produtos extraídos: {len(produtos)}")
```

---

## 3. Scraping Paralelo (Alta Performance)

### Exemplo com ThreadPoolExecutor:

```python
from concurrent.futures import ThreadPoolExecutor, as_completed
from app.scraper_factory import ScraperFactory
import time

def scrape_single_product(url):
    """Função para scraping de um único produto"""
    try:
        scraper = ScraperFactory.create_scraper('amazon')
        produto = scraper.scrape_product(url)

        if produto and not produto.get('_fallback'):
            return {
                'success': True,
                'url': url,
                'produto': produto
            }
        else:
            return {
                'success': False,
                'url': url,
                'error': 'Fallback product'
            }
    except Exception as e:
        return {
            'success': False,
            'url': url,
            'error': str(e)
        }

# Lista de URLs
urls = [
    'https://www.amazon.com.br/dp/B0DFQCWQDR',
    'https://www.amazon.com.br/dp/B0DFQH2YD3',
    'https://www.amazon.com.br/dp/B0DFQBVL87',
    'https://www.amazon.com.br/dp/B0DFQG9KWV',
    'https://www.amazon.com.br/dp/B0DFQFMZ9Y',
]

print(f"🚀 Iniciando scraping paralelo de {len(urls)} produtos...")
start_time = time.time()

# Scraping paralelo com 3 workers
with ThreadPoolExecutor(max_workers=3) as executor:
    # Submeter todas as tarefas
    future_to_url = {
        executor.submit(scrape_single_product, url): url
        for url in urls
    }

    # Processar resultados conforme completam
    resultados = []
    for future in as_completed(future_to_url):
        resultado = future.result()
        resultados.append(resultado)

        if resultado['success']:
            print(f"✅ {resultado['produto']['titulo'][:50]}")
        else:
            print(f"❌ {resultado['url']} - {resultado['error']}")

# Estatísticas
sucessos = sum(1 for r in resultados if r['success'])
elapsed = time.time() - start_time

print(f"\n📊 Resumo:")
print(f"   Total: {len(resultados)}")
print(f"   Sucessos: {sucessos}")
print(f"   Falhas: {len(resultados) - sucessos}")
print(f"   Tempo: {elapsed:.1f}s")
print(f"   Média: {elapsed/len(resultados):.1f}s/produto")
```

---

## 4. Integração com Banco de Dados

### Exemplo com Supabase:

```python
from app.scraper_factory import ScraperFactory
from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

# Inicializar Supabase
supabase = create_client(
    os.getenv('SUPABASE_URL'),
    os.getenv('SUPABASE_KEY')
)

def scrape_and_save(url):
    """Scrape produto e salvar no banco"""
    scraper = ScraperFactory.create_scraper('amazon')
    produto = scraper.scrape_product(url)

    if produto and not produto.get('_fallback'):
        # Preparar dados para o banco
        data = {
            'titulo': produto['titulo'],
            'preco': produto['preco_atual'],
            'link': produto['link'],
            'link_afiliado': produto['afiliado_link'],
            'imagem': produto['imagem'],
            'plataforma': 'Amazon',
            'data_scraping': 'now()'
        }

        # Salvar no Supabase
        result = supabase.table('produtos').insert(data).execute()

        print(f"✅ Produto salvo no banco: {produto['titulo'][:50]}")
        return result
    else:
        print(f"❌ Falha ao extrair produto: {url}")
        return None

# Testar
url = 'https://www.amazon.com.br/dp/B0DFQCWQDR'
scrape_and_save(url)
```

---

## 5. Webhook Notification

### Exemplo enviando para Discord/Slack:

```python
from app.scraper_factory import ScraperFactory
import requests

def scrape_and_notify(url, webhook_url):
    """Scrape produto e enviar notificação"""
    scraper = ScraperFactory.create_scraper('amazon')
    produto = scraper.scrape_product(url)

    if produto and not produto.get('_fallback'):
        # Preparar mensagem
        mensagem = {
            "content": "🎉 Novo produto encontrado!",
            "embeds": [{
                "title": produto['titulo'][:100],
                "url": produto['afiliado_link'],
                "color": 3447003,
                "fields": [
                    {
                        "name": "💰 Preço",
                        "value": produto['preco_atual'],
                        "inline": True
                    },
                    {
                        "name": "🏪 Plataforma",
                        "value": "Amazon",
                        "inline": True
                    }
                ],
                "thumbnail": {
                    "url": produto['imagem']
                }
            }]
        }

        # Enviar para webhook
        response = requests.post(webhook_url, json=mensagem)

        if response.status_code == 200:
            print("✅ Notificação enviada!")
        else:
            print(f"❌ Erro ao enviar notificação: {response.status_code}")

        return produto
    else:
        print("❌ Falha ao extrair produto")
        return None

# Testar
url = 'https://www.amazon.com.br/dp/B0DFQCWQDR'
webhook = 'https://discord.com/api/webhooks/...'
scrape_and_notify(url, webhook)
```

---

## 6. Monitoramento de Preços

### Exemplo de alerta de desconto:

```python
from app.scraper_factory import ScraperFactory
import time

def monitor_price(url, preco_alvo, intervalo=3600):
    """
    Monitora preço de um produto

    Args:
        url: URL do produto
        preco_alvo: Preço desejado (string: "R$ 100,00")
        intervalo: Intervalo de verificação em segundos
    """
    scraper = ScraperFactory.create_scraper('amazon')

    print(f"🔍 Monitorando produto...")
    print(f"   Preço alvo: {preco_alvo}")
    print(f"   Intervalo: {intervalo}s ({intervalo/3600:.1f}h)")

    while True:
        produto = scraper.scrape_product(url)

        if produto and not produto.get('_fallback'):
            preco_atual = produto['preco_atual']
            print(f"\n⏰ {time.strftime('%H:%M:%S')}")
            print(f"   Preço atual: {preco_atual}")

            # Comparar preços (remover "R$" e converter)
            try:
                valor_atual = float(preco_atual.replace('R$', '').replace('.', '').replace(',', '.').strip())
                valor_alvo = float(preco_alvo.replace('R$', '').replace('.', '').replace(',', '.').strip())

                if valor_atual <= valor_alvo:
                    print(f"\n🎉 ALERTA! Preço caiu para {preco_atual}!")
                    print(f"   Link: {produto['afiliado_link']}")
                    # Aqui você pode enviar notificação
                    break
                else:
                    print(f"   Ainda acima do alvo...")
            except Exception as e:
                print(f"   ⚠️ Erro ao comparar preços: {e}")
        else:
            print("❌ Falha ao extrair produto")

        print(f"   Próxima verificação em {intervalo}s...")
        time.sleep(intervalo)

# Testar (verificar a cada 1 hora)
url = 'https://www.amazon.com.br/dp/B0DFQCWQDR'
monitor_price(url, preco_alvo="R$ 100,00", intervalo=3600)
```

---

## 7. Comparação de Preços (Multi-plataforma)

### Exemplo Amazon vs Mercado Livre:

```python
from app.scraper_factory import ScraperFactory

def comparar_produtos(urls_dict):
    """
    Compara preços entre plataformas

    Args:
        urls_dict: {'Amazon': 'url1', 'Mercado Livre': 'url2'}
    """
    resultados = {}

    for plataforma, url in urls_dict.items():
        scraper = ScraperFactory.create_scraper(
            'amazon' if 'amazon' in url else 'mercadolivre'
        )

        produto = scraper.scrape_product(url)

        if produto and not produto.get('_fallback'):
            resultados[plataforma] = {
                'titulo': produto['titulo'],
                'preco': produto['preco_atual'],
                'link': produto['afiliado_link']
            }

    # Comparar preços
    print("\n📊 Comparação de Preços:")
    print("="*80)

    for plataforma, info in resultados.items():
        print(f"\n{plataforma}:")
        print(f"   {info['titulo'][:60]}")
        print(f"   💰 {info['preco']}")
        print(f"   🔗 {info['link'][:60]}...")

    # Encontrar melhor preço
    precos = {}
    for plataforma, info in resultados.items():
        try:
            valor = float(info['preco'].replace('R$', '').replace('.', '').replace(',', '.').strip())
            precos[plataforma] = valor
        except:
            pass

    if precos:
        melhor = min(precos, key=precos.get)
        print(f"\n🏆 Melhor preço: {melhor} - R$ {precos[melhor]:.2f}")

    return resultados

# Testar
urls = {
    'Amazon': 'https://www.amazon.com.br/dp/B0DFQCWQDR',
    'Mercado Livre': 'https://www.mercadolivre.com.br/p/MLB...'
}

comparar_produtos(urls)
```

---

## 8. Export para CSV/Excel

### Exemplo salvando em arquivo:

```python
from app.scraper_factory import ScraperFactory
import csv
from datetime import datetime

def scrape_to_csv(urls, filename='produtos.csv'):
    """Scrape produtos e salvar em CSV"""
    scraper = ScraperFactory.create_scraper('amazon')

    # Preparar CSV
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'Data', 'Título', 'Preço', 'Link',
            'Link Afiliado', 'Imagem', 'Status'
        ])

        for i, url in enumerate(urls, 1):
            print(f"[{i}/{len(urls)}] Processando...")

            produto = scraper.scrape_product(url)

            if produto and not produto.get('_fallback'):
                writer.writerow([
                    datetime.now().strftime('%Y-%m-%d %H:%M'),
                    produto['titulo'],
                    produto['preco_atual'],
                    produto['link'],
                    produto['afiliado_link'],
                    produto['imagem'],
                    'Sucesso'
                ])
                print(f"✅ {produto['titulo'][:50]}")
            else:
                writer.writerow([
                    datetime.now().strftime('%Y-%m-%d %H:%M'),
                    'N/A', 'N/A', url, 'N/A', 'N/A', 'Falhou'
                ])
                print(f"❌ Falhou")

    print(f"\n✅ Dados salvos em: {filename}")

# Testar
urls = [
    'https://www.amazon.com.br/dp/B0DFQCWQDR',
    'https://www.amazon.com.br/dp/B0DFQH2YD3',
]

scrape_to_csv(urls)
```

---

## 9. Retry com Exponential Backoff

### Exemplo robusto com múltiplas tentativas:

```python
from app.scraper_factory import ScraperFactory
import time

def scrape_with_retry(url, max_attempts=5, base_delay=2):
    """
    Scraping com retry e exponential backoff

    Args:
        url: URL do produto
        max_attempts: Número máximo de tentativas
        base_delay: Delay base em segundos
    """
    scraper = ScraperFactory.create_scraper('amazon')

    for attempt in range(1, max_attempts + 1):
        print(f"Tentativa {attempt}/{max_attempts}...")

        produto = scraper.scrape_product(url)

        # Verificar se obteve dados válidos
        if produto and not produto.get('_fallback'):
            print(f"✅ Sucesso na tentativa {attempt}!")
            return produto

        if attempt < max_attempts:
            # Exponential backoff
            delay = base_delay * (2 ** (attempt - 1))
            print(f"❌ Falhou. Aguardando {delay}s...")
            time.sleep(delay)

    print(f"❌ Falhou após {max_attempts} tentativas")
    return None

# Testar
url = 'https://www.amazon.com.br/dp/B0DFQCWQDR'
produto = scrape_with_retry(url)
```

---

## 10. Logging Avançado

### Exemplo com logs detalhados:

```python
import logging
from app.scraper_factory import ScraperFactory

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraping.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def scrape_with_logging(url):
    """Scraping com logging detalhado"""
    logger.info(f"Iniciando scraping: {url}")

    try:
        scraper = ScraperFactory.create_scraper('amazon')
        produto = scraper.scrape_product(url)

        if produto and not produto.get('_fallback'):
            logger.info(f"✅ Sucesso: {produto['titulo'][:50]}")
            logger.info(f"   Preço: {produto['preco_atual']}")
            return produto
        else:
            logger.warning(f"⚠️ Produto retornado como fallback")
            return None

    except Exception as e:
        logger.error(f"❌ Erro: {str(e)}", exc_info=True)
        return None

# Testar
url = 'https://www.amazon.com.br/dp/B0DFQCWQDR'
scrape_with_logging(url)
```

---

## 📝 Dicas de Uso

### ✅ Boas Práticas:

1. **Rate Limiting**: Adicione delays entre requisições (já implementado)
2. **Error Handling**: Sempre trate exceções
3. **Logging**: Use logs para debug e monitoramento
4. **Retry Logic**: Implemente retry com backoff
5. **Resource Cleanup**: Feche browsers quando terminar
6. **Parallel Limits**: Não use mais de 5 workers simultâneos
7. **Timeout Config**: Ajuste timeouts conforme necessário

### ❌ O que Evitar:

1. **Muitas requisições simultâneas** (max 5 workers)
2. **Sem delays** entre requisições
3. **Ignorar erros** sem tratamento
4. **Não limpar recursos** (browsers)
5. **Timeouts muito baixos** (< 30s)
6. **Scraping 24/7 sem pausas**

---

## 🚀 Próximos Passos

Explore a documentação completa:
- `SELENIUM_SETUP.md` - Setup e configuração
- `RESUMO_IMPLEMENTACAO_SELENIUM.md` - Visão geral do sistema
- `test_selenium_amazon.py` - Testes completos

---

**Happy Scraping!** 🎉
