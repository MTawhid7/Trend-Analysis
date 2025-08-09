import re
import json
from typing import Dict, List, Any, Optional, Callable
from logger import setup_logger

logger = setup_logger(__name__)

# A curated set of keywords for baseline fashion trend extraction.
FASHION_KEYWORDS = {
    "silhouettes": [
        "oversized",
        "fitted",
        "boxy",
        "flowy",
        "cropped",
        "maxi",
        "mini",
        "a-line",
        "balloon",
        "asymmetrical",
        "straight-leg",
    ],
    "fabrics": [
        "silk",
        "denim",
        "leather",
        "lace",
        "tulle",
        "knit",
        "wool",
        "satin",
        "velvet",
        "cotton",
        "linen",
        "cashmere",
    ],
    "patterns": [
        "floral",
        "striped",
        "polka dot",
        "animal print",
        "geometric",
        "tie-dye",
        "plaid",
        "gingham",
        "paisley",
    ],
    "accessories": [
        "belt",
        "scarf",
        "bag",
        "hat",
        "boots",
        "sneakers",
        "jewelry",
        "sunglasses",
        "gloves",
        "sandals",
        "heels",
    ],
    "colors": [
        "red",
        "blue",
        "green",
        "pink",
        "yellow",
        "beige",
        "brown",
        "black",
        "white",
        "pastel",
        "burgundy",
        "lavender",
        "mustard",
        "navy",
        "silver",
        "gold",
    ],
}


class TrendExtractor:
    """
    Extracts structured fashion data from raw text using both keyword and AI methods.
    """

    def _keyword_extract(self, text: str) -> Dict[str, List[str]]:
        """A simple keyword-based extraction (fast, deterministic)."""
        text_l = text.lower()
        extracted = {category: [] for category in FASHION_KEYWORDS}
        for category, keywords in FASHION_KEYWORDS.items():
            for kw in keywords:
                if kw.lower() in text_l:
                    extracted[category].append(kw)

        # Deduplicate results
        for category in extracted:
            extracted[category] = sorted(list(set(extracted[category])))

        logger.debug(f"Keyword extraction results: {extracted}")
        return extracted

    def _ai_structured_extract(
        self, text: str, llm_client: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """Asks an LLM to extract structured data. Returns an empty dict if no client is provided."""
        if llm_client is None:
            logger.info("No LLM client provided; skipping AI extraction.")
            return {}

        logger.info("Running AI-powered structured extraction...")
        schema_prompt = (
            "Extract fashion trend information from the following article text. "
            "Respond with a single, valid JSON object containing these keys: 'colors' (list of strings), "
            "'silhouettes' (list of strings), 'fabrics' (list of strings), 'patterns' (list of strings), "
            "'accessories' (list of strings), 'themes' (list of strings), and 'styling_notes' (a brief string). "
            "Use concise keywords. If a key is not mentioned, provide an empty list or string.\n\n"
            f"Article text (first 5000 chars):\n{text[:5000]}"
        )

        try:
            response_text = llm_client(schema_prompt)
            parsed_json = json.loads(response_text)
            logger.debug(f"Successfully parsed JSON from LLM: {parsed_json}")
            return parsed_json
        except Exception as e:
            logger.exception(f"LLM extraction failed: {e}")
            return {}

    def _merge_extractions(self, base: Dict, ai: Dict) -> Dict[str, Any]:
        """
        Merges keyword-based and AI-based extractions, with AI results taking precedence.
        """
        merged = {}
        all_keys = set(base.keys()) | set(ai.keys())

        for key in all_keys:
            ai_values = ai.get(key) or []
            base_values = base.get(key) or []

            # Ensure values are lists for consistent processing
            if not isinstance(ai_values, list):
                ai_values = [ai_values] if ai_values else []
            if not isinstance(base_values, list):
                base_values = [base_values] if base_values else []

            # Combine lists, remove duplicates, and prioritize AI results
            combined = sorted(list(set(ai_values + base_values)))
            merged[key] = combined

        logger.debug(f"Merged extraction results: {merged}")
        return merged

    def extract(
        self, articles: Dict[str, str], llm_client: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Main extraction method to process a dictionary of articles.
        It aggregates trends from all articles into a single, unified dictionary.

        Args:
            articles: A dictionary mapping site names to their text content.
            llm_client: An optional callable LLM client for AI extraction.

        Returns:
            A single dictionary summarizing the extracted trends from all sources.
        """
        if not articles:
            logger.warning(
                "No articles provided to extract from. Returning empty result."
            )
            return {}

        full_text = " ".join(articles.values())

        keyword_results = self._keyword_extract(full_text)
        ai_results = self._ai_structured_extract(full_text, llm_client=llm_client)

        final_extraction = self._merge_extractions(keyword_results, ai_results)

        logger.info(f"Final extracted data: {final_extraction}")
        return final_extraction
