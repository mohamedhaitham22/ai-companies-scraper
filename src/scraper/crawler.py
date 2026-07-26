import time
import requests
from typing import List, Tuple, Optional
from ..config import TARGET_URL, DEFAULT_HEADERS, REQUEST_TIMEOUT, REQUEST_DELAY, MAX_RETRIES
from ..models.company import Company, Category
from .parser import AIxploriaParser
from ..utils.logger import logger

class AIxploriaCrawler:
    """HTTP Crawler for AIxploria website"""

    def __init__(self, parser: Optional[AIxploriaParser] = None):
        self.parser = parser or AIxploriaParser()
        self.session = requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)

    def fetch_page(self, url: str) -> Optional[str]:
        """Fetch raw HTML content of a URL with retry logic"""
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                logger.info(f"Fetching [attempt {attempt}/{MAX_RETRIES}]: {url}")
                response = self.session.get(url, timeout=REQUEST_TIMEOUT)
                response.raise_for_status()
                response.encoding = "utf-8"
                return response.text
            except requests.RequestException as e:
                logger.warning(f"Request failed for {url}: {e}")
                if attempt < MAX_RETRIES:
                    time.sleep(REQUEST_DELAY * attempt)
        logger.error(f"Failed to fetch {url} after {MAX_RETRIES} attempts.")
        return None

    def scrape_ultimate_list(self) -> Tuple[List[Category], List[Company]]:
        """Scrape the main ultimate list page"""
        logger.info(f"Starting scrape for target: {TARGET_URL}")
        html = self.fetch_page(TARGET_URL)
        if not html:
            return [], []

        return self.parser.parse_all(html)

    def scrape_category_page(self, category: Category) -> List[Company]:
        """Scrape a specific category page for extra tools"""
        if not category.url:
            return []

        time.sleep(REQUEST_DELAY)
        html = self.fetch_page(category.url)
        if not html:
            return []

        # Parse companies on category page
        _, companies = self.parser.parse_all(html)
        for c in companies:
            c.category = category.title
            c.category_slug = category.id

        return companies

    def scrape_deep(self, max_categories: int = 10) -> Tuple[List[Category], List[Company]]:
        """Scrape main page and deep crawl top N category pages"""
        categories, companies = self.scrape_ultimate_list()
        companies_dict = {c.id: c for c in companies}

        logger.info(f"Starting deep crawl of top {min(len(categories), max_categories)} categories...")
        for idx, cat in enumerate(categories[:max_categories]):
            logger.info(f"[{idx+1}/{min(len(categories), max_categories)}] Crawling category: {cat.title}")
            extra_companies = self.scrape_category_page(cat)
            for c in extra_companies:
                if c.id not in companies_dict:
                    companies_dict[c.id] = c

        logger.info(f"Deep crawl completed. Total companies harvested: {len(companies_dict)}")
        return categories, list(companies_dict.values())
