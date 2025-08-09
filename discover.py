import os
from googleapiclient.discovery import build
from logger import setup_logger
from config import GOOGLE_SEARCH_API_KEY, SEARCH_ENGINE_ID
from typing import List, Optional

logger = setup_logger(__name__)


class Discovery:
    """
    Uses the Google Custom Search API to find relevant websites.
    """

    def __init__(
        self,
        api_key: Optional[str] = GOOGLE_SEARCH_API_KEY,
        cx: Optional[str] = SEARCH_ENGINE_ID,
    ):
        # The __init__ signature is updated to reflect that the inputs can be None.

        # This explicit check satisfies the type checker.
        if not api_key or not cx:
            # This logic is redundant because of config.py, but it's good practice.
            raise ValueError("Google Search API key and Search Engine ID must be set.")

        # After the check above, the type checker knows these are strings.
        self.api_key = api_key
        self.cx = cx
        self.service = build("customsearch", "v1", developerKey=self.api_key)

    def search_for_sites(
        self, query: str, num_results: int = 10
    ) -> Optional[List[str]]:
        """
        Performs a search and returns a list of URLs.
        """
        try:
            logger.info(f"Performing dynamic search for query: '{query}'")
            response = (
                self.service.cse().list(q=query, cx=self.cx, num=num_results).execute()
            )

            if "items" not in response:
                logger.warning("Google Search API returned no items for the query.")
                return None

            urls = [item["link"] for item in response["items"]]
            logger.info(f"Discovered {len(urls)} URLs for scraping.")
            return urls

        except Exception as e:
            logger.error(f"An error occurred during Google Search API call: {e}")
            return None
