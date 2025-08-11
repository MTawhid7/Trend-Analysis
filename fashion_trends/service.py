from typing import Callable
from .models import FashionTrend
from .prompt_template import PROMPT_TEMPLATE
from .api_client import fetch_from_gemini
from .extractor import parse_and_validate
from .logger import logger


def get_fashion_trends(
    season: str,
    year: int,
    fetch_client: Callable[[str], str] = fetch_from_gemini,
    parser: Callable[[str], FashionTrend] = parse_and_validate,
) -> FashionTrend:
    """
    Orchestrates fetching and parsing of fashion trends data.

    Args:
        season: The season for the trend report.
        year: The year for the trend report.
        fetch_client: A function that takes a prompt and returns raw text.
        parser: A function that takes raw text and returns a FashionTrend object.

    Returns:
        A validated FashionTrend object.
    """
    logger.info(f"Fetching fashion trends for {season} {year}")
    prompt = PROMPT_TEMPLATE.format(season=season, year=year)

    raw_text = fetch_client(prompt)
    trend_data = parser(raw_text)

    return trend_data
