from typing import Dict, List, Any
from logger import setup_logger

logger = setup_logger(__name__)


def generate_combinations(
    extracted_data: Dict[str, Any],
    primary_category: str = "fabrics",
    max_combinations: int = 5,
) -> List[Dict[str, Any]]:
    """
    Generates a list of distinct trend combinations from the extracted data,
    anchored by a primary category (e.g., "fabrics").
    """
    combinations = []

    primary_items = extracted_data.get(primary_category)

    if not primary_items:
        logger.warning(f"No items found for primary category '{primary_category}'.")
        return [extracted_data]

    items_to_process = primary_items[:max_combinations]
    logger.info(
        f"Generating up to {len(items_to_process)} combinations based on '{primary_category}'."
    )

    for item in items_to_process:
        combo = extracted_data.copy()

        combo[primary_category] = [item]
        combo["headline"] = f"{item.title()} Trend"

        # --- THIS IS THE CORRECTED LINE ---
        # Add a key to remember what the primary category was for this combo.
        combo["primary_category"] = primary_category

        combinations.append(combo)

    return combinations
