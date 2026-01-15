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


def _sync_google_search(query: str, cx: str, key: str, num_results: int):
    service = build("customsearch", "v1", developerKey=key)
    return service.cse().list(q=query, cx=cx, num=num_results).execute()


async def find_images_for_trend_async(
    trend_keyword: str,
    search_query: str,
    image_style_guide: str,
    num_search_results: int = 3,
    num_images_to_select: int = 3,
) -> tuple[str, list[str]]:
    logger.info(f"STARTING async task for query: '{search_query}'")

    # --- PHASE A: Google Search ---
    try:
        if not GOOGLE_API_KEY or not SEARCH_ENGINE_ID:
            logger.error("Google API Key or Search Engine ID is not set.")
            return search_query, []

        enhanced_query = (
            f"{search_query} -site:amazon.com -site:pinterest.com -site:aliexpress.com"
        )

        result = await asyncio.to_thread(
            _sync_google_search,
            enhanced_query,
            SEARCH_ENGINE_ID,
            GOOGLE_API_KEY,
            num_search_results,
        )

        if "items" in result and result["items"]:
            top_urls = [item["link"] for item in result["items"]]
            logger.info(
                f"SUCCESS [Search]: Found {len(top_urls)} URLs for query '{search_query}'"
            )
        else:
            logger.warning(f"NO results found for query '{search_query}'")
            return search_query, []
    except Exception as e:
        logger.error(f"ERROR [Search]: {e}")
        return search_query, []

    # --- PHASE B: Scrape ALL URLs and combine image sources ---
    all_image_sources: list[str] = []
    for url in top_urls:
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch()
                page = await browser.new_page()
                await page.route(
                    re.compile(r"(\.css)|(\.woff)|(\.woff2)"),
                    lambda route: route.abort(),
                )
                await page.route(
                    re.compile(r"(\.png)|(\.jpg)|(\.jpeg)|(\.webp)|(\.avif)|(\.gif)"),
                    lambda route: route.abort(),
                )
                await page.goto(url, wait_until="domcontentloaded", timeout=60000)
                html_content = await page.content()
                await browser.close()

            soup = BeautifulSoup(html_content, "html.parser")
            for img_tag in soup.find_all("img"):
                if isinstance(img_tag, Tag):
                    src = img_tag.get("src") or img_tag.get("data-src")
                    if isinstance(src, str) and src.startswith("http"):
                        all_image_sources.append(src)
            logger.info(
                f"SUCCESS [Scrape]: Found {len(all_image_sources)} total sources after scraping {url}."
            )
        except Exception as e:
            logger.error(f"ERROR [Scrape]: Failed to scrape {url}. Error: {e}")
            continue

    # --- PHASE C: Use Gemini to Curate from the combined list ---
    if not all_image_sources:
        return search_query, []
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        prompt = f"""You are an AI Art Director. From the following list of URLs, choose the top {num_images_to_select} that best match the style: '{image_style_guide}' for the trend '{trend_keyword}'. Rules: No ads, high-quality, direct image links only. Output MUST be a valid JSON array of strings."""

        all_image_info_text = " ".join(all_image_sources)

        response = await asyncio.to_thread(
            client.models.generate_content,
            model="gemini-2.5-flash",
            contents=[prompt, all_image_info_text[:20000]],
        )

        # --- THIS IS THE FIX ---
        # 1. Get the response text into a variable.
        output_text = response.text

        # 2. Check if it's None or empty before proceeding. This is the type guard.
        if not output_text:
            logger.warning("Gemini response was empty.")
            return search_query, []

        # 3. Now it's safe to use output_text, as we know it's a string.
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
