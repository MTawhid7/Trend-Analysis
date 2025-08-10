import time  # New import for adding delays
from discover import Discovery
from scraper import TrendScraper
from extractor import TrendExtractor
from prompt_builder import PromptBuilder
from image_client import ImageClient
from combination_generator import generate_combinations  # New import
from logger import setup_logger
from config import GOOGLE_API_KEY
from typing import Optional, Callable

logger = setup_logger(__name__)


# The create_gemini_client_func() does not need to change.
def create_gemini_client_func() -> Optional[Callable[[str], str]]:
    if not GOOGLE_API_KEY:
        logger.info("GOOGLE_API_KEY not found; Gemini client will be unavailable.")
        return None
    try:
        from google import genai

        client = genai.Client()
        logger.info("Initialized Google GenAI Client successfully.")

        def client_func(prompt: str) -> str:
            try:
                model_name = "gemini-1.5-flash-latest"
                response = client.models.generate_content(
                    model=model_name, contents=prompt
                )
                return response.text or ""
            except Exception as e:
                logger.error(f"Error calling Gemini API: {e}")
                return ""

        return client_func
    except Exception as e:
        logger.error(f"Failed to initialize Gemini client: {e}")
        return None


def main():
    """
    The main pipeline, now with dynamic site discovery and multi-image generation.
    """
    logger.info("Starting fashion trend image generation pipeline...")
    try:
        # --- STAGES 1-3: DISCOVERY, SCRAPING, EXTRACTION (No changes here) ---
        discovery = Discovery()
        search_query = "latest fashion trends"
        urls_to_scrape = discovery.search_for_sites(
            search_query, num_results=5
        )  # Reduced results to get better quality text

        if not urls_to_scrape:
            logger.error("Discovery phase failed to find any URLs.")
            return

        gemini_client_func = create_gemini_client_func()
        scraper = TrendScraper()
        articles = scraper.scrape_urls(urls_to_scrape)

        if not articles:
            logger.error("Scraping phase failed to retrieve content.")
            return

        extractor = TrendExtractor()
        extracted_data = extractor.extract(articles, llm_client=gemini_client_func)

        if not extracted_data:
            logger.error("No data was extracted from the articles.")
            return

        # --- NEW PHASE: COMBINATION GENERATION ---
        # We will create up to 5 combinations based on the "fabrics" category.
        trend_combinations = generate_combinations(
            extracted_data, primary_category="fabrics", max_combinations=5
        )

        # --- FINAL STAGE: LOOP AND GENERATE IMAGES ---
        prompt_builder = PromptBuilder()
        image_client = ImageClient()

        for i, combo_data in enumerate(trend_combinations):
            logger.info(
                f"--- Processing Combination {i+1}/{len(trend_combinations)}: {combo_data.get('headline', 'N/A')} ---"
            )

            # Build a specific prompt for this combination.
            image_prompt = prompt_builder.build(
                combo_data, headline=combo_data.get("headline", "Fashion Trend")
            )

            # Generate the image for this specific prompt.
            image_client.generate_image(
                image_prompt,
                filename_prefix=f"trend_{combo_data[combo_data['primary_category']][0]}",  # e.g., trend_denim
            )

            # --- CRITICAL: Add a delay to respect API rate limits ---
            if i < len(trend_combinations) - 1:  # No need to wait after the last one
                delay = 10  # seconds
                logger.info(f"Waiting for {delay} seconds to avoid rate limiting...")
                time.sleep(delay)

        logger.info("All image combinations have been generated successfully.")

    except Exception as e:
        logger.exception(f"An unexpected error occurred in the main pipeline: {e}")


if __name__ == "__main__":
    main()
