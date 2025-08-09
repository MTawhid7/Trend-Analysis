from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
from bs4 import BeautifulSoup
from config import DEFAULT_TIMEOUT, USER_AGENT, SITE_MAP
from logger import setup_logger
import re
from typing import Dict, List, Optional

logger = setup_logger(__name__)


class ScraperError(Exception):
    """Custom exception for scraping errors."""

    pass


class TrendScraper:
    """
    A class to scrape fashion trend articles from websites.
    """

    def __init__(self, sites: Optional[List[str]] = None):
        """
        Initializes the scraper with a list of site keys.
        Args:
            sites: A list of keys from SITE_MAP to scrape (e.g., ['vogue', 'whowhatwear']).
                   Defaults to all sites in SITE_MAP.
        """
        self.site_keys = sites or list(SITE_MAP.keys())

    def _fetch_site_text(self, url: str, timeout: int = DEFAULT_TIMEOUT) -> str:
        """
        Fetches and extracts visible text content from a single URL using Playwright.
        """
        logger.debug(f"Fetching URL: {url}")
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(user_agent=USER_AGENT)
                page = context.new_page()
                page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                html = page.content()
                browser.close()
        except PWTimeout:
            logger.error(f"Timeout error while fetching {url}")
            raise ScraperError(f"Timeout occurred while fetching {url}")
        except Exception as e:
            logger.exception(f"An unexpected error occurred while fetching {url}")
            raise ScraperError(f"Failed to fetch page content for {url}: {e}")

        soup = BeautifulSoup(html, "html.parser")
        paragraphs = [p.get_text(separator=" ", strip=True) for p in soup.find_all("p")]
        text = "\n".join(paragraphs)
        text = re.sub(r"\s+", " ", text).strip()
        logger.debug(f"Extracted {len(text)} characters from {url}")
        return text

    def fetch_trends(self) -> Dict[str, str]:
        """
        Fetches trend articles from the configured list of sites.
        Returns:
            A dictionary mapping site keys to their extracted text content.
        """
        results = {}
        logger.info(f"Starting to scrape sites: {self.site_keys}")
        for key in self.site_keys:
            url = SITE_MAP.get(key)
            if not url:
                logger.warning(f"Site key '{key}' not found in SITE_MAP. Skipping.")
                continue
            try:
                results[key] = self._fetch_site_text(url)
            except ScraperError as e:
                logger.error(f"Could not scrape {key}: {e}")
        return results
