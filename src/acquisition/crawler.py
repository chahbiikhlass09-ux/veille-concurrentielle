import logging
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

logger = logging.getLogger(__name__)

def is_allowed_by_robots(url: str, user_agent: str = "*") -> bool:
    try:
        parsed = urlparse(url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        rp = RobotFileParser()
        rp.set_url(robots_url)
        rp.read()
        return rp.can_fetch(user_agent, url)
    except Exception:
        return True

def extract_urls(start_url: str, max_urls: int = 20, delay: float = 1.0) -> list[str]:
    if not is_allowed_by_robots(start_url):
        logger.warning(f"Crawling bloqué par robots.txt pour {start_url}")
        return []

    try:
        headers = {'User-Agent': 'Mozilla/5.0 (compatible; CI-Bot/1.0)'}
        response = requests.get(start_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        domain = urlparse(start_url).netloc
        
        urls = set()
        for link in soup.find_all('a', href=True):
            full_url = urljoin(start_url, link['href'])
            parsed = urlparse(full_url)
            
            if parsed.netloc == domain and parsed.scheme in ['http', 'https']:
                if is_allowed_by_robots(full_url):
                    clean_url = parsed._replace(fragment='').geturl()
                    urls.add(clean_url)
                    
            if len(urls) >= max_urls:
                break
                
        logger.info(f"Crawling: {len(urls)} URLs trouvées depuis {start_url}")
        time.sleep(delay)
        return list(urls)
        
    except Exception as e:
        logger.exception(f"Erreur lors du crawling de {start_url}")
        return []