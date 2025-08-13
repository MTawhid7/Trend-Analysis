import os
import json
import re
import asyncio
from bs4 import BeautifulSoup, Tag
from .logger import logger

from playwright.async_api import async_playwright

from googleapiclient.discovery import build

from google import genai
from google.genai import types
from .config import GEMINI_API_KEY

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
SEARCH_ENGINE_ID = os.getenv("SEARCH_ENGINE_ID")


def _extract_json_from_string(text: str) -> str | None:
    start_index = text.find("[")
    end_index = text.rfind("]")
    if start_index != -1 and end_index != -1 and end_index > start_index:
        return text[start_index : end_index + 1]
    return None


def _sync_google_search(query: str, cx: str, key: str):
    service = build("customsearch", "v1", developerKey=key)
    return service.cse().list(q=query, cx=cx, num=1).execute()


async def find_images_for_trend_async(
    trend_keyword: str, search_query: str, image_style_guide: str
) -> tuple[str, list[str]]:
    logger.info(f"STARTING async task for query: '{search_query}'")

    # --- PHASE A: Google Search (Run Synchronously in a Separate Thread) ---
    try:
        # --- FIX #1 & #2: Check for None before using credentials ---
        # This 'if' block acts as a type guard. After this point, the static
        # analyzer knows that GOOGLE_API_KEY and SEARCH_ENGINE_ID must be strings.
        if not GOOGLE_API_KEY or not SEARCH_ENGINE_ID:
            logger.error("Google API Key or Search Engine ID is not set in .env file.")
            return search_query, []

        enhanced_query = (
            f"{search_query} -site:amazon.com -site:pinterest.com -site:aliexpress.com"
        )

        result = await asyncio.to_thread(
            _sync_google_search, enhanced_query, SEARCH_ENGINE_ID, GOOGLE_API_KEY
        )

        if "items" in result and result["items"]:
            top_result_url = result["items"][0]["link"]
            logger.info(f"SUCCESS [Search]: Found URL for query '{search_query}'")
        else:
            logger.warning(f"NO results found for query '{search_query}'")
            return search_query, []
    except Exception as e:
        logger.error(f"ERROR [Search]: {e}")
        return search_query, []

    # --- PHASE B: Scrape with Async Playwright ---
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            await page.route(
                re.compile(r"(\.css)|(\.woff)|(\.woff2)"), lambda route: route.abort()
            )
            await page.route(
                re.compile(r"(\.png)|(\.jpg)|(\.jpeg)|(\.webp)|(\.avif)|(\.gif)"),
                lambda route: route.abort(),
            )
            await page.goto(
                top_result_url, wait_until="domcontentloaded", timeout=60000
            )
            html_content = await page.content()
            await browser.close()

        soup = BeautifulSoup(html_content, "html.parser")
        image_sources: list[str] = []
        for img_tag in soup.find_all("img"):
            if isinstance(img_tag, Tag):
                src = img_tag.get("src") or img_tag.get("data-src")
                if isinstance(src, str) and src.startswith("http"):
                    image_sources.append(src)
        all_image_info_text = " ".join(image_sources)
        logger.info(
            f"SUCCESS [Scrape]: Found {len(image_sources)} sources from {top_result_url}."
        )
    except Exception as e:
        logger.error(f"ERROR [Scrape]: {e}")
        return search_query, []

    # --- PHASE C: Use Gemini (Run Synchronously in a Separate Thread) ---
    if not all_image_info_text:
        return search_query, []
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        prompt = f"""You are an AI Art Director. From the following list of URLs, choose the top 3 that best match the style: '{image_style_guide}' for the trend '{trend_keyword}'. Rules: No ads, high-quality, direct image links only. Output MUST be a valid JSON array of strings."""

        response = await asyncio.to_thread(
            client.models.generate_content,
            model="gemini-2.5-flash",
            contents=[prompt, all_image_info_text],
        )

        # --- FIX #3: Check for None before using the response text ---
        # This 'if' block acts as a type guard for response.text.
        output_text = response.text
        if not output_text:
            logger.warning("Gemini response was empty.")
            return search_query, []

        # Inside this block, the analyzer knows output_text is a string.
        json_str = _extract_json_from_string(output_text)
        if json_str:
            selected_images = json.loads(json_str)
            logger.info(f"SUCCESS [Gemini]: Selected {len(selected_images)} images.")
            return search_query, selected_images
        else:
            logger.warning("NO valid JSON array found in Gemini response.")
            return search_query, []
    except Exception as e:
        logger.error(f"ERROR [Gemini]: {e}")
        return search_query, []
