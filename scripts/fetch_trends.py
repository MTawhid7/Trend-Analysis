import json
from fashion_trends.logger import logger
from fashion_trends.service import get_fashion_trends
from fashion_trends.image_scout import find_images_for_trend

if __name__ == "__main__":
    logger.info("Fashion Trends Fetcher started")

    try:
        # ======================================================================
        #                     YOUR CREATIVE CONTROL PANEL
        # ======================================================================
        # Set these variables to steer the trend generation.
        target_audience = "High-net-worth fashion investors"
        target_region = "New York City, USA"
        target_core_theme = "Power dressing in modern silhouettes"

        # Define the style of image you want for Phase 2.
        # Options: "editorial fashion photography", "street style photos",
        # "runway looks", "product flatlays", "vintage film photography"
        target_image_style = "editorial fashion photography"
        # ======================================================================

        # --- PHASE 1: Generate the Trend Report ---
        logger.info("--- Phase 1: Generating Fashion Trend Report & Search Queries ---")

        trend_report = get_fashion_trends(
            season="Spring/Summer",
            year=2025,
            audience=target_audience,
            region=target_region,
            core_theme=target_core_theme,
        )

        with open("fashion_trends.json", "w") as f:
            f.write(trend_report.model_dump_json(indent=2))
        logger.info("Trend report with search queries saved to fashion_trends.json")

        # --- PHASE 2: Finding Images via AI-Guided Search ---
        logger.info("\n--- Phase 2: Finding Images via AI-Guided Search ---")
        search_queries = trend_report.suggested_searches
        if not search_queries:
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
            for query in search_queries:
                # Pass the new style guide variable to the function
                validated_urls = find_images_for_trend(
                    trend_keyword=trend_to_visualize,
                    search_query=query,
                    image_style_guide=target_image_style,
                )
                if validated_urls:
                    all_found_urls[query] = validated_urls

            if all_found_urls:
                with open("trend_images.json", "w") as f:
                    json.dump(all_found_urls, f, indent=2)
                logger.info("Found and validated URLs and saved to trend_images.json")
            else:
                logger.info("Finished scouting, but no URLs were validated.")

    except Exception as e:
        logger.exception("A critical error occurred in the main process.")
    finally:
        logger.info("\nFashion Trends Fetcher finished.")
