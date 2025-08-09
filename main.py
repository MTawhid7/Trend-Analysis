from discover import Discovery
from scraper import TrendScraper
from extractor import TrendExtractor
from prompt_builder import PromptBuilder
from image_client import ImageClient
from logger import setup_logger
from config import GOOGLE_API_KEY
from typing import Optional, Callable

logger = setup_logger(__name__)


def create_gemini_client_func() -> Optional[Callable[[str], str]]:
    """
    Initializes the Google GenAI Client and returns a callable function
    if the API key is available. Otherwise, returns None.
    """
    if not GOOGLE_API_KEY:
        logger.info("GOOGLE_API_KEY not found; Gemini client will be unavailable.")
        return None

    try:
        from google import genai

        client = genai.Client(api_key=GOOGLE_API_KEY)
        logger.info("Initialized Google GenAI Client successfully.")

        def client_func(
            prompt: str,
        ) -> str:  # This function promises to always return a string.
            """A wrapper that uses the `client.models.generate_content` method."""
            try:
                model_path = "models/gemini-1.5-pro-latest"
                response = client.models.generate_content(
                    model=model_path, contents=prompt
                )
                # --- THIS IS THE CORRECTED LINE ---
                # Ensure we always return a string, even if response.text is None.
                return response.text or ""
            except Exception as e:
                logger.error(f"Error calling Gemini API with model {model_path}: {e}")
                return ""  # Returning an empty string satisfies the type hint.

        return client_func

    except ImportError:
        logger.warning(
            "The 'google-genai' package is not installed. Gemini client is unavailable."
        )
        return None
    except Exception as e:
        logger.error(
            f"An unexpected error occurred during Google GenAI Client initialization: {e}"
        )
        return None


def main():
    """
    The main pipeline, with dynamic site discovery and Gemini for AI extraction.
    """
    logger.info("Starting fashion trend image generation pipeline...")
    try:
        discovery = Discovery()
        search_query = "latest fashion trend articles"
        urls_to_scrape = discovery.search_for_sites(search_query)

        if not urls_to_scrape:
            logger.error(
                "Discovery phase failed to find any URLs. Terminating pipeline."
            )
            return

        gemini_client_func = create_gemini_client_func()

        scraper = TrendScraper()
        articles = scraper.scrape_urls(urls_to_scrape)

        if not articles:
            logger.error(
                "Scraping phase failed to retrieve content. Terminating pipeline."
            )
            return

        extractor = TrendExtractor()
        extracted_data = extractor.extract(articles, llm_client=gemini_client_func)

        if not extracted_data:
            logger.error(
                "No data was extracted from the articles. Terminating pipeline."
            )
            return

        prompt_builder = PromptBuilder()
        image_prompt = prompt_builder.build(
            extracted_data, headline=f"Trends from: {search_query}"
        )

        image_client = ImageClient()
        image_path = image_client.generate_image(
            image_prompt, filename_prefix="master_trend"
        )

        if image_path:
            logger.info(f"Pipeline finished successfully. Image saved at: {image_path}")
        else:
            logger.error("Pipeline finished with an error during image generation.")

    except Exception as e:
        logger.exception(f"An unexpected error occurred in the main pipeline: {e}")


if __name__ == "__main__":
    main()
