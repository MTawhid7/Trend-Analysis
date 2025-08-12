from typing import Optional
from .models import FashionTrend
from .prompt_template import PROMPT_TEMPLATE
from .api_client import fetch_from_gemini
from .extractor import parse_and_validate
from .logger import logger


def get_fashion_trends(
    season: str,
    year: int,
    audience: Optional[str] = None,
    region: Optional[str] = None,
    core_theme: Optional[str] = None,
) -> FashionTrend:
    """
    Orchestrates fetching and parsing of fashion trends data, now with
    optional creative contexts.
    """
    logger.info(
        f"Fetching fashion trends for {season} {year} (Audience: {audience}, Region: {region}, Theme: {core_theme})"
    )

    # --- Build a context string based on the provided inputs ---
    contexts = []
    if audience:
        contexts.append(f"for the audience: {audience}")
    if region:
        contexts.append(f"for the region of: {region}")
    if core_theme:
        contexts.append(f"with a core inspiration of: '{core_theme}'")

    # This will join the contexts (e.g., "for the audience: Gen Z for the region of: Tokyo")
    # or be an empty string if no contexts are provided.
    context_string = " ".join(contexts)

    # Format the prompt with the new context string
    prompt = PROMPT_TEMPLATE.format(
        season=season, year=year, context_string=context_string
    )

    raw_text = fetch_from_gemini(prompt)
    trend_data = parse_and_validate(raw_text)

    return trend_data
