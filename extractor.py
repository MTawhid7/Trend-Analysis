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

        schema_prompt = "You must respond ONLY with valid JSON. Do not include any explanatory text..."  # The prompt itself is fine, keeping it short for brevity.

        try:
            response_text = llm_client(schema_prompt)

            if not response_text:
                logger.warning("LLM returned empty response")
                return {}

            logger.debug(f"Raw LLM response: {repr(response_text)}")

            clean_response = response_text.strip()

            # Remove markdown code blocks if present
            if clean_response.startswith("```"):
                lines = clean_response.split("\n")
                # --- THIS IS THE CORRECTED LOGIC ---
                # Check the first line of the list, not the list itself.
                if lines and lines[0].startswith("```"):
                    lines = lines[1:]
                if lines and lines[-1].strip() == "```":
                    lines = lines[:-1]
                clean_response = "\n".join(lines)

            start_brace = clean_response.find("{")
            end_brace = clean_response.rfind("}")

            if start_brace != -1 and end_brace != -1 and start_brace < end_brace:
                json_str = clean_response[start_brace : end_brace + 1]
                logger.debug(f"Extracted JSON string: {json_str[:200]}...")

                parsed_json = json.loads(json_str)

                expected_keys = {
                    "colors",
                    "silhouettes",
                    "fabrics",
                    "patterns",
                    "accessories",
                    "themes",
                    "styling_notes",
                }
                if not all(key in parsed_json for key in expected_keys):
                    logger.warning(
                        f"LLM response missing keys. Got: {list(parsed_json.keys())}"
                    )
                    for key in expected_keys:
                        parsed_json.setdefault(
                            key, [] if key != "styling_notes" else ""
                        )

                logger.debug(f"Successfully parsed JSON from LLM: {parsed_json}")
                return parsed_json

            else:
                logger.error("Could not find valid JSON braces in LLM response")
                return {}

        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {e}")
            logger.error(f"Problematic response text: {repr(response_text[:500])}")
            return {}
        except Exception as e:
            logger.exception(f"LLM extraction failed: {e}")
            return {}

    def _merge_extractions(self, base: Dict, ai: Dict) -> Dict[str, Any]:
        """Merges keyword-based and AI-based extractions..."""
        merged = {}
        all_keys = set(base.keys()) | set(ai.keys())
        for key in all_keys:
            ai_values = ai.get(key) or []
            base_values = base.get(key) or []
            if not isinstance(ai_values, list):
                ai_values = [ai_values] if ai_values else []
            if not isinstance(base_values, list):
                base_values = [base_values] if base_values else []
            combined = sorted(list(set(ai_values + base_values)))
            merged[key] = combined
        logger.debug(f"Merged extraction results: {merged}")
        return merged

    def extract(
        self, articles: Dict[str, str], llm_client: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """Main extraction method..."""
        if not articles:
            logger.warning("No articles provided to extract from.")
            return {}
        full_text = " ".join(articles.values())
        keyword_results = self._keyword_extract(full_text)
        ai_results = self._ai_structured_extract(full_text, llm_client=llm_client)
        final_extraction = self._merge_extractions(keyword_results, ai_results)
        logger.info(f"Final extracted data: {final_extraction}")
        return final_extraction
