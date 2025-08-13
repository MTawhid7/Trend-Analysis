import json
import asyncio
from fashion_trends.logger import logger
from fashion_trends.service import get_fashion_trends
from fashion_trends.image_scout import find_images_for_trend_async

async def main():
    logger.info("Fashion Trends Fetcher started")

    try:
        # ======================================================================
        #                     CREATIVE CONTROL PANEL
        # ======================================================================
        target_audience = "High-fashion luxury market"
        target_region = "Paris, France — Palais-Royal"
        target_core_theme = "Model-off-duty + Parisian chic"
        target_image_style = "Runway photography (editorial lighting)"
        # ======================================================================

        # --- PHASE 1: Trend Report Generation ---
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

        # --- PHASE 2: CONCURRENT Image Scouting ---
        logger.info("\n--- Phase 2: Finding Images via AI-Guided Search (Running Concurrently) ---")
        search_queries = trend_report.suggested_searches
        if not search_queries:
            logger.warning("No suggested searches found in report. Skipping image scouting.")
            return

        trend_to_visualize = trend_report.key_pieces[0] if trend_report.key_pieces else "the main theme"
        logger.info(f"Searching for images of: '{trend_to_visualize}'")

        tasks = []
        for query in search_queries:
            task = find_images_for_trend_async(
                trend_keyword=trend_to_visualize,
                search_query=query,
                image_style_guide=target_image_style
            )
            tasks.append(task)

        results = await asyncio.gather(*tasks)

        all_found_urls = {}
        for query, validated_urls in results:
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

if __name__ == "__main__":
    asyncio.run(main())
