import json
from fashion_trends.logger import logger
from fashion_trends.service import get_fashion_trends
from fashion_trends.image_scout import find_images_for_trend

if __name__ == "__main__":
    logger.info("Fashion Trends Fetcher started")

    try:
        # --- PHASE 1: Generate the Trend Report ---
        logger.info("--- Phase 1: Generating Fashion Trend Report & Search Queries ---")
        trend_report = get_fashion_trends("Spring/Summer", 2025)

        with open("fashion_trends.json", "w") as f:
            f.write(trend_report.model_dump_json(indent=2))
        logger.info("Trend report with search queries saved to fashion_trends.json")

        # --- PHASE 2: Finding Images via AI-Guided Search ---
        logger.info("\n--- Phase 2: Finding Images via AI-Guided Search ---")

        # ==============================================================================
        #                               THE FIX IS HERE
        # ==============================================================================
        # We access the 'suggested_searches' attribute, which matches the model.
        search_queries = trend_report.suggested_searches

        if not search_queries:
            # The log message is also updated for clarity.
            logger.warning(
                "No suggested searches found in report. Skipping image scouting."
            )
        else:
            trend_to_visualize = (
                trend_report.key_pieces[0]
                if trend_report.key_pieces
                else "the main theme"
            )
            logger.info(f"Searching for images of: '{trend_to_visualize}'")

            all_found_urls = {}
            # The loop variable is renamed for clarity (it holds a query, not a URL).
            for query in search_queries:
                # The function is now called with the query.
                validated_urls = find_images_for_trend(trend_to_visualize, query)
                if validated_urls:
                    all_found_urls[query] = validated_urls

            if all_found_urls:
                with open("trend_images.json", "w") as f:
                    json.dump(all_found_urls, f, indent=2)
                logger.info("Found and validated URLs and saved to trend_images.json")
            else:
                logger.info("Finished scouting, but no URLs were validated.")
        # ==============================================================================

    except Exception as e:
        logger.exception("A critical error occurred in the main process.")
    finally:
        logger.info("\nFashion Trends Fetcher finished.")
