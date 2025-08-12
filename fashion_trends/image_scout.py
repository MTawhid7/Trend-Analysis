import os
import json
import time
from bs4 import BeautifulSoup, Tag
from .logger import logger

from playwright.sync_api import sync_playwright

from googleapiclient.discovery import build
from google import genai
from .config import GEMINI_API_KEY

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
SEARCH_ENGINE_ID = os.getenv("SEARCH_ENGINE_ID")


def _extract_json_from_string(text: str) -> str | None:
    start_index = text.find("[")
    end_index = text.rfind("]")
    if start_index != -1 and end_index != -1 and end_index > start_index:
        return text[start_index : end_index + 1]
    return None


def find_images_for_trend(trend_keyword: str, search_query: str) -> list[str]:
    logger.info(
        f"Using search query: '{search_query}' to find images for '{trend_keyword}'"
    )

    # --- PHASE A: Google Search ---
    try:
        # (This section is perfect, no changes)
        if not GOOGLE_API_KEY or not SEARCH_ENGINE_ID:
            logger.error("Google API Key or Search Engine ID is not set.")
            return []
        service = build("customsearch", "v1", developerKey=GOOGLE_API_KEY)
        result = (
            service.cse().list(q=search_query, cx=SEARCH_ENGINE_ID, num=1).execute()
        )
        if "items" in result and result["items"]:
            top_result_url = result["items"][0]["link"]
            logger.info(f"Top search result found: {top_result_url}")
        else:
            logger.warning(
                f"Google Search returned no results for query: '{search_query}'"
            )
            return []
    except Exception as e:
        logger.error(f"Failed to execute Google search. Error: {e}")
        return []

    # --- PHASE B: Scrape with Playwright ---
    logger.info(f"Navigating to {top_result_url} with Playwright...")
    start_time = time.time()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()

            # --- THIS IS THE FIX ---
            # 'load' is a more reliable event than 'networkidle'. It waits for the
            # main content to load without getting stuck on tracking scripts.
            # We also increase the timeout to 30 seconds for very slow pages.
            page.goto(top_result_url, wait_until="load", timeout=30000)

            html_content = page.content()
            browser.close()

        duration = time.time() - start_time
        logger.info(f"Successfully scraped page content in {duration:.2f} seconds.")

        soup = BeautifulSoup(html_content, "html.parser")
        image_sources: list[str] = []
        for img_tag in soup.find_all("img"):
            if isinstance(img_tag, Tag):
                src = img_tag.get("src")
                if isinstance(src, str) and src.startswith("http"):
                    image_sources.append(src)
        all_image_info_text = " ".join(image_sources)
        logger.info(f"Found {len(image_sources)} potential image sources on the page.")

    except Exception as e:
        logger.error(
            f"Failed to scrape content with Playwright from URL {top_result_url}. Error: {e}"
        )
        return []

    # --- PHASE C: Gemini Analysis ---
    if not all_image_info_text:
        # (This section is perfect, no changes)
        logger.warning("No image sources found on the page to analyze.")
        return []
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        analysis_prompt = f"""
        Analyze the following list of image source URLs. Select the 2-3 URLs
        that best represent the fashion trend: "{trend_keyword}".
        Rules: Complete URLs to an image file only. Ignore logos/icons.
        Your output MUST be a single, valid JSON array of strings. Do not add any other text.
        """
        response = client.models.generate_content(
            model="gemini-2.5-flash", contents=[analysis_prompt, all_image_info_text]
        )
        output_text = response.text or ""
        if not output_text.strip():
            logger.warning("AI analysis returned no text output.")
            return []
        json_string = _extract_json_from_string(output_text)
        if not json_string:
            logger.error(
                f"Could not find a JSON array in the model's output. Raw: {output_text[:200]}..."
            )
            return []
        try:
            final_image_urls = json.loads(json_string)
            if isinstance(final_image_urls, list):
                logger.info(
                    f"AI successfully selected {len(final_image_urls)} relevant image URLs."
                )
                return final_image_urls
        except json.JSONDecodeError:
            logger.error(
                f"Failed to parse the extracted JSON string. Extracted: {json_string[:200]}..."
            )
            return []
        return []
    except Exception as e:
        logger.exception("An error occurred during Gemini analysis.")
        return []
