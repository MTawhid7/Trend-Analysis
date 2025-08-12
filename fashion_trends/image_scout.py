import os
import json
import re  # Import the regular expressions library
from bs4 import BeautifulSoup, Tag
from .logger import logger

from playwright.sync_api import sync_playwright

from googleapiclient.discovery import build
from google import genai
from .config import GEMINI_API_KEY

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
SEARCH_ENGINE_ID = os.getenv("SEARCH_ENGINE_ID")


def _extract_json_from_string(text: str) -> str | None:
    # This helper function remains the same
    start_index = text.find("[")
    end_index = text.rfind("]")
    if start_index != -1 and end_index != -1 and end_index > start_index:
        return text[start_index : end_index + 1]
    return None


def find_images_for_trend(
    trend_keyword: str, search_query: str, image_style_guide: str
) -> list[str]:
    logger.info(
        f"Using search query: '{search_query}' to find images for '{trend_keyword}'"
    )

    # --- PHASE A: Google Search (No changes needed) ---
    try:
        enhanced_query = (
            f"{search_query} -site:amazon.com -site:pinterest.com -site:aliexpress.com"
        )
        logger.info(f"Enhanced search query: '{enhanced_query}'")
        service = build("customsearch", "v1", developerKey=GOOGLE_API_KEY)
        result = (
            service.cse().list(q=enhanced_query, cx=SEARCH_ENGINE_ID, num=1).execute()
        )
        if "items" in result and result["items"]:
            top_result_url = result["items"][0]["link"]
            logger.info(f"Top search result found: {top_result_url}")
        else:
            logger.warning(
                f"Google Search returned no results for query: '{enhanced_query}'"
            )
            return []
    except Exception as e:
        logger.error(f"Failed to execute Google search. Error: {e}")
        return []

    # --- PHASE B: Optimized Scraping with Playwright ---
    logger.info(f"Navigating to {top_result_url} with Playwright...")
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()

            # --- THIS IS THE UPGRADE ---
            # Block unnecessary resources to dramatically speed up page loading.
            # We only need the HTML to find the image tags.
            page.route(
                re.compile(r"(\.css)|(\.woff)|(\.woff2)"), lambda route: route.abort()
            )
            page.route(
                re.compile(r"(\.png)|(\.jpg)|(\.jpeg)|(\.webp)|(\.avif)|(\.gif)"),
                lambda route: route.abort(),
            )

            # Use a more lenient wait condition and a longer timeout as a final safety net.
            page.goto(top_result_url, wait_until="domcontentloaded", timeout=60000)

            html_content = page.content()
            browser.close()

        soup = BeautifulSoup(html_content, "html.parser")
        image_sources: list[str] = []
        for img_tag in soup.find_all("img"):
            if isinstance(img_tag, Tag):
                # Check multiple attributes where image URLs might be stored
                src = img_tag.get("src") or img_tag.get("data-src")
                if isinstance(src, str) and src.startswith("http"):
                    image_sources.append(src)

        all_image_info_text = " ".join(image_sources)
        logger.info(f"Found {len(image_sources)} potential image sources on the page.")

    except Exception as e:
        logger.error(
            f"Failed to scrape content with Playwright from URL {top_result_url}. Error: {e}"
        )
        return []

    # --- PHASE C: Gemini Analysis (No changes needed) ---
    if not all_image_info_text:
        logger.warning("No image sources found on the page to analyze.")
        return []
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        analysis_prompt = f"""
        You are a Chief Art Director for a major fashion magazine. Your task is to curate a selection of images
        from the provided list of URLs that visually represent the fashion trend: "{trend_keyword}".
        You must be extremely selective. The final images must have high artistic merit and align with the
        requested style: "{image_style_guide}".
        CRITICAL RULES: Avoid e-commerce (product shots on white backgrounds, banners, ads). Select for Quality.
        Output MUST be a single, valid JSON array of strings.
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
                    f"AI successfully curated {len(final_image_urls)} high-quality image URLs."
                )
                return final_image_urls
        except json.JSONDecodeError:
            logger.error(
                f"Failed to parse the curated JSON string. Extracted: {json_string[:200]}..."
            )
            return []
        return []
    except Exception as e:
        logger.exception("An error occurred during Gemini analysis.")
        return []
