from config import PROMPT_TEMPLATE
from logger import setup_logger
from typing import Dict, Any

logger = setup_logger(__name__)


class PromptBuilder:
    """
    Builds a detailed, effective image generation prompt from structured trend data.
    """

    def build(
        self, extracted_data: Dict[str, Any], headline: str = "Latest Fashion Trend"
    ) -> str:
        """
        Constructs a prompt using a template and extracted trend data.
        Provides sensible defaults for any missing information.

        Args:
            extracted_data: A dictionary with keys like 'silhouettes', 'fabrics', etc.
            headline: A top-level headline for the trend.

        Returns:
            A fully formatted string ready for an image generation API.
        """
        if not extracted_data:
            logger.warning("Extracted data is empty. Building a generic prompt.")

        # Provide defaults for missing keys to ensure the prompt is always valid
        silhouettes = (
            ", ".join(extracted_data.get("silhouettes", []))
            or "modern mixed silhouettes"
        )
        fabrics = (
            ", ".join(extracted_data.get("fabrics", [])) or "a variety of rich fabrics"
        )
        patterns = (
            ", ".join(extracted_data.get("patterns", [])) or "subtle, elegant patterns"
        )
        accessories = (
            ", ".join(extracted_data.get("accessories", [])) or "minimalist accessories"
        )
        colors = (
            ", ".join(extracted_data.get("colors", []))
            or "a palette of neutral and seasonal tones"
        )
        styling = extracted_data.get(
            "styling_notes", "editorial layering with dynamic poses"
        )

        # Define standard shot details for a consistent high-fashion look
        shot_details = (
            "full-body shot, 3/4 pose, 35mm lens effect, dramatic studio lighting"
        )

        prompt = PROMPT_TEMPLATE.format(
            headline=headline,
            silhouettes=silhouettes,
            fabrics=fabrics,
            patterns=patterns,
            accessories=accessories,
            colors=colors,
            styling=styling,
            shot_details=shot_details,
        )

        logger.info("Successfully built image generation prompt.")
        logger.debug(f"Built prompt: {prompt}")
        return prompt
