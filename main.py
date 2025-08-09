from scraper import TrendScraper
from extractor import TrendExtractor
from prompt_builder import PromptBuilder
from image_client import ImageClient
from logger import setup_logger
from config import GOOGLE_API_KEY
from typing import Optional, Callable

# Set up the logger at the top level.
logger = setup_logger(__name__)

# --- Correctly Initialize the NEW Google GenAI Client ---
genai_client = None
try:
    from google import genai

    if GOOGLE_API_KEY:
        genai_client = genai.Client(api_key=GOOGLE_API_KEY)
        logger.info("Initialized Google GenAI Client successfully.")
    else:
        logger.warning("GOOGLE_API_KEY not found; Gemini client will be unavailable.")
except ImportError:
    logger.warning(
        "The 'google-genai' package is not installed. Gemini client is unavailable."
    )
except Exception as e:
    logger.error(
        f"An unexpected error occurred during Google GenAI Client initialization: {e}"
    )


def create_gemini_client_func() -> Optional[Callable[[str], str]]:
    """
    If the client was initialized, this returns a simple function that
    the TrendExtractor can use to make API calls.
    """
    if genai_client:
        logger.info("Gemini client function is available for the extractor.")

        def client_func(prompt: str) -> str:
            """A wrapper that uses the new SDK's `client.models.generate_content` method."""
            try:
                # The model identifier, including the 'models/' prefix.
                model_path = "models/gemini-1.5-pro-latest"

                # --- THIS IS THE CORRECTED LINE ---
                # The parameter is `model`, not `model_name`.
                response = genai_client.models.generate_content(
                    model=model_path, contents=prompt
                )
                return response.text or ""
            except Exception as e:
                logger.error(f"Error calling Gemini API with model {model_path}: {e}")
                return ""

        return client_func
    return None


def main():
    """
    This is the main, corrected pipeline that is compatible with all your modules
    and uses the new `google-genai` SDK correctly.
    """
    logger.info("Starting fashion trend image generation pipeline...")
    try:
        # 1. Create the AI client function.
        gemini_client_func = create_gemini_client_func()

        # 2. Scrape trend articles using the correct method name `fetch_trends`.
        scraper = TrendScraper()
        articles = scraper.fetch_trends()

        if not articles:
            logger.error("No articles were scraped. Terminating pipeline.")
            return

        # 3. Extract data, passing the new client function.
        extractor = TrendExtractor()
        extracted_data = extractor.extract(articles, llm_client=gemini_client_func)

        if not extracted_data:
            logger.error(
                "No data was extracted from the articles. Terminating pipeline."
            )
            return

        # 4. Build a single prompt for the image generation API.
        prompt_builder = PromptBuilder()
        image_prompt = prompt_builder.build(
            extracted_data, headline="Synthesized Fashion Trends"
        )

        # 5. Generate and save the image.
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
