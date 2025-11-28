import logging
import time
import random
from typing import Optional, Dict, Any
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
import threading

logger = logging.getLogger(__name__)

class SeleniumScraper:
    """
    Scraper usando Selenium para contornar proteções anti-bot
    Mantém um pool de browsers para requisições simultâneas
    """

    def __init__(self, max_browsers: int = 5):
        self.max_browsers = max_browsers
        self.browser_pool = []
        self.pool_lock = threading.Lock()
        self._init_browser_pool()

    def _init_browser_pool(self):
        """Inicializa um pool de browsers para uso simultâneo"""
        logger.info(f"Inicializando pool de {self.max_browsers} browsers...")

    def _create_browser(self) -> webdriver.Chrome:
        """Cria uma nova instância do Chrome em modo headless"""
        chrome_options = Options()

        # Configurações para modo headless e anti-detecção
        chrome_options.add_argument('--headless=new')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')

        # User agent realista
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        # Remover sinais de automação
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        # Preferências adicionais
        prefs = {
            'profile.default_content_setting_values': {
                'images': 2,  # Desabilitar imagens para mais velocidade
                'javascript': 1
            }
        }
        chrome_options.add_experimental_option('prefs', prefs)

        try:
            # Tentar usar webdriver-manager primeiro
            try:
                service = Service(ChromeDriverManager().install())
                driver = webdriver.Chrome(service=service, options=chrome_options)
            except Exception as e1:
                logger.warning(f"WebDriver Manager falhou: {e1}")
                logger.info("Tentando usar ChromeDriver do PATH...")
                # Fallback: tentar usar ChromeDriver do PATH
                driver = webdriver.Chrome(options=chrome_options)

            # Script para esconder características de webdriver
            driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': '''
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    });
                    Object.defineProperty(navigator, 'plugins', {
                        get: () => [1, 2, 3, 4, 5]
                    });
                    Object.defineProperty(navigator, 'languages', {
                        get: () => ['pt-BR', 'pt', 'en-US', 'en']
                    });
                '''
            })

            logger.info("Browser Chrome criado com sucesso")
            return driver

        except Exception as e:
            logger.error(f"Erro ao criar browser Chrome: {e}")
            logger.error("SOLUÇÃO: Certifique-se de ter o Google Chrome instalado e ChromeDriver no PATH")
            logger.error("Download ChromeDriver: https://chromedriver.chromium.org/downloads")
            raise

    def _get_browser_from_pool(self) -> webdriver.Chrome:
        """Obtém um browser do pool ou cria um novo se necessário"""
        with self.pool_lock:
            if self.browser_pool:
                return self.browser_pool.pop()
            else:
                logger.info("Pool vazio, criando novo browser...")
                return self._create_browser()

    def _return_browser_to_pool(self, driver: webdriver.Chrome):
        """Retorna um browser ao pool para reutilização"""
        with self.pool_lock:
            if len(self.browser_pool) < self.max_browsers:
                try:
                    # Limpar cookies e cache
                    driver.delete_all_cookies()
                    self.browser_pool.append(driver)
                    logger.debug(f"Browser retornado ao pool. Pool size: {len(self.browser_pool)}")
                except Exception as e:
                    logger.warning(f"Erro ao retornar browser ao pool: {e}")
                    self._close_browser(driver)
            else:
                self._close_browser(driver)

    def _close_browser(self, driver: webdriver.Chrome):
        """Fecha um browser de forma segura"""
        try:
            driver.quit()
            logger.debug("Browser fechado com sucesso")
        except Exception as e:
            logger.warning(f"Erro ao fechar browser: {e}")

    def fetch_page(self, url: str, wait_for_selector: Optional[str] = None,
                   timeout: int = 30) -> Optional[str]:
        """
        Busca uma página usando Selenium

        Args:
            url: URL da página
            wait_for_selector: Seletor CSS para aguardar carregar
            timeout: Tempo máximo de espera em segundos

        Returns:
            HTML da página ou None em caso de erro
        """
        driver = None
        try:
            driver = self._get_browser_from_pool()
            logger.info(f"Acessando {url} com Selenium...")

            # Adicionar delay aleatório antes de acessar
            time.sleep(random.uniform(1, 3))

            driver.get(url)

            # Aguardar elemento específico se fornecido
            if wait_for_selector:
                try:
                    WebDriverWait(driver, timeout).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, wait_for_selector))
                    )
                    logger.info(f"Elemento {wait_for_selector} carregado com sucesso")
                except TimeoutException:
                    logger.warning(f"Timeout aguardando elemento {wait_for_selector}")
            else:
                # Aguardar carregamento básico da página
                time.sleep(random.uniform(2, 4))

            # Scroll para simular comportamento humano
            self._simulate_human_behavior(driver)

            # Pegar HTML da página
            html_content = driver.page_source

            logger.info(f"Página carregada com sucesso. Tamanho: {len(html_content)} bytes")

            # Retornar browser ao pool
            self._return_browser_to_pool(driver)

            return html_content

        except WebDriverException as e:
            logger.error(f"Erro do WebDriver ao acessar {url}: {e}")
            if driver:
                self._close_browser(driver)
            return None

        except Exception as e:
            logger.error(f"Erro inesperado ao fazer scraping com Selenium: {e}")
            if driver:
                self._close_browser(driver)
            return None

    def _simulate_human_behavior(self, driver: webdriver.Chrome):
        """Simula comportamento humano com scroll e movimentos"""
        try:
            # Scroll suave até o final da página
            total_height = driver.execute_script("return document.body.scrollHeight")
            viewport_height = driver.execute_script("return window.innerHeight")

            current_position = 0
            scroll_step = viewport_height // 3

            while current_position < total_height:
                # Scroll gradual
                driver.execute_script(f"window.scrollTo(0, {current_position});")
                time.sleep(random.uniform(0.1, 0.3))
                current_position += scroll_step

            # Scroll de volta para o topo
            driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(random.uniform(0.2, 0.5))

        except Exception as e:
            logger.debug(f"Erro ao simular comportamento: {e}")

    def fetch_with_retry(self, url: str, max_retries: int = 3,
                        wait_for_selector: Optional[str] = None) -> Optional[str]:
        """
        Busca página com tentativas de retry

        Args:
            url: URL da página
            max_retries: Número máximo de tentativas
            wait_for_selector: Seletor CSS para aguardar

        Returns:
            HTML da página ou None
        """
        for attempt in range(max_retries):
            try:
                logger.info(f"Tentativa {attempt + 1}/{max_retries} para {url}")
                html = self.fetch_page(url, wait_for_selector)

                if html and len(html) > 1000:  # Verificar se obteve conteúdo válido
                    logger.info(f"Sucesso na tentativa {attempt + 1}")
                    return html
                else:
                    logger.warning(f"HTML vazio ou muito pequeno na tentativa {attempt + 1}")

            except Exception as e:
                logger.error(f"Erro na tentativa {attempt + 1}: {e}")

            if attempt < max_retries - 1:
                wait_time = random.uniform(2, 5) * (attempt + 1)
                logger.info(f"Aguardando {wait_time:.1f}s antes da próxima tentativa...")
                time.sleep(wait_time)

        logger.error(f"Todas as {max_retries} tentativas falharam para {url}")
        return None

    def close_all_browsers(self):
        """Fecha todos os browsers do pool"""
        with self.pool_lock:
            logger.info(f"Fechando {len(self.browser_pool)} browsers do pool...")
            for driver in self.browser_pool:
                self._close_browser(driver)
            self.browser_pool.clear()

    def __del__(self):
        """Destrutor para garantir que todos os browsers sejam fechados"""
        try:
            self.close_all_browsers()
        except:
            pass


# Instância global do Selenium Scraper (lazy initialization)
_selenium_scraper_instance: Optional[SeleniumScraper] = None
_selenium_lock = threading.Lock()


def get_selenium_scraper() -> SeleniumScraper:
    """Retorna a instância singleton do SeleniumScraper"""
    global _selenium_scraper_instance

    with _selenium_lock:
        if _selenium_scraper_instance is None:
            _selenium_scraper_instance = SeleniumScraper(max_browsers=5)
        return _selenium_scraper_instance
