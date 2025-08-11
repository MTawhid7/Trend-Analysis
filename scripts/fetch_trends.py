from fashion_trends.service import get_fashion_trends
from fashion_trends.logger import logger

if __name__ == "__main__":
    logger.info("Fashion Trends Fetcher started")

    try:
        trend = get_fashion_trends("Spring/Summer", 2025)
        json_output = trend.model_dump_json(indent=2)

        with open("fashion_trends.json", "w") as f:
            f.write(json_output)

        logger.info("Trends saved to fashion_trends.json")
    except Exception as e:
        logger.exception("Process failed")

    logger.info("Fashion Trends Fetcher finished")
