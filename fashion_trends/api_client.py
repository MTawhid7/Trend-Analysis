import os
from google import genai
from google.genai import types
from .config import MODEL_NAME
from .logger import logger


def fetch_from_gemini(prompt: str) -> str:
    """
    Fetches fashion trend data from the Gemini API using the genai.Client pattern.
    It automatically uses the GEMINI_API_KEY environment variable.

    For Gemini 2.5 Flash model support.
    """
    try:
        # 1. Instantiate the client, which reads GEMINI_API_KEY from the environment.
        client = genai.Client()

        # 2. Call the API using the correct config parameter structure for Gemini 2.5 Flash
        # Use types.GenerateContentConfig with response_mime_type for JSON output
        response = client.models.generate_content(
            model=MODEL_NAME,  # Should be 'gemini-2.5-flash' for the stable version
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                max_output_tokens=8192,  # Gemini 2.5 Flash supports up to 8192 output tokens
                temperature=0.1,  # Optional: lower temperature for more consistent JSON output
            ),
        )

        # 3. Handle potential None response and access text properly
        if response and response.text:
            logger.debug(f"Raw API response: {response.text[:300]}...")
            return response.text.strip()
        else:
            logger.error("Received empty or None response from Gemini API")
            raise ValueError("Empty response received from Gemini API")

    except TypeError as e:
        # This error is a strong indicator of a parameter name mismatch.
        logger.error(
            "A TypeError occurred, which often means an incorrect parameter name "
            "was passed to the 'generate_content' method. Please verify the SDK version "
            "and the method signature. Error: %s",
            e,
        )
        raise
    except Exception as e:
        logger.exception("An unexpected error occurred while calling the Gemini API.")
        raise
