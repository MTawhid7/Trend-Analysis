import os
from google import genai
from google.genai import types
from .config import MODEL_NAME, GEMINI_API_KEY  # Import the key directly
from .logger import logger


def fetch_from_gemini(prompt: str) -> str:
    """
    Queries Gemini and returns the text response, configured for large JSON output.
    """
    try:
        # FIX #1: Explicitly pass the GEMINI_API_KEY to the client.
        # This permanently solves the 403 PERMISSION_DENIED error.
        client = genai.Client(api_key=GEMINI_API_KEY)

        # FIX #2: Increase the token limit to prevent 'MAX_TOKENS' error.
        # 512 was too small for the detailed JSON. 8192 is a safe, large value.
        generate_cfg = types.GenerateContentConfig(
            max_output_tokens=8192,
            temperature=0.2,
            # We are asking for JSON, so we must specify the mime type here.
            response_mime_type="application/json",
        )

        logger.debug(
            "Calling Gemini model '%s' with prompt: %.200s", MODEL_NAME, prompt
        )
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=generate_cfg,
        )

        # Safer text extraction logic
        if response and response.text:
            text = response.text.strip()
            logger.debug("Gemini response received.")
            return text
        else:
            logger.error(
                "Received empty or None response from Gemini API: %s", response
            )
            raise ValueError("Empty response received from Gemini API")

    except Exception as e:
        logger.exception("An unexpected error occurred while calling the Gemini API.")
        raise
