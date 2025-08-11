import json
from pydantic import ValidationError
from .models import FashionTrend
from .logger import logger


def parse_and_validate(raw_text: str) -> FashionTrend:
    """
    Parses a raw JSON string and validates it against the FashionTrend model.
    """
    try:
        # The API in JSON mode should return a clean JSON string
        parsed_json = json.loads(raw_text)
    except json.JSONDecodeError:
        logger.error(
            "Invalid JSON format received from Gemini API. Raw text: %s", raw_text
        )
        raise

    try:
        trend_data = FashionTrend(**parsed_json)
        logger.info("Successfully parsed and validated fashion trends data")
        return trend_data
    except ValidationError as e:
        # Pydantic's validation error is very informative
        logger.error(f"Schema validation failed: {e}")
        raise
