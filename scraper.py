from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
from bs4 import BeautifulSoup
from config import DEFAULT_TIMEOUT, USER_AGENT
from logger import setup_logger
import re
from typing import Dict, List, Optional

logger = setup_logger(__name__)


class ScraperError(Exception):
    """Custom exception for scraping errors."""

    pass


class TrendScraper:
    """
    A class to scrape fashion trend articles from a given list of URLs.
    """

    def _fetch_site_text(self, url: str, timeout: int = DEFAULT_TIMEOUT) -> str:
        """Fetches and extracts visible text content from a single URL."""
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

    def scrape_urls(self, urls: List[str]) -> Dict[str, str]:
        """
        Scrapes a list of URLs and returns a dictionary of their content.
        The URL itself is used as the key.
        """
        if not urls:
            logger.warning("No URLs provided to scrape.")
            return {}

        results = {}
        logger.info(f"Starting to scrape {len(urls)} discovered sites...")
        for url in urls:
            try:
                results[url] = self._fetch_site_text(url)
            except ScraperError as e:
                logger.error(f"Could not scrape {url}: {e}")
        return results
