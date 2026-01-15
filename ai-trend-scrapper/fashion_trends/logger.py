import logging
from logging.handlers import RotatingFileHandler
from .config import LOG_FILE

logger = logging.getLogger("fashion_trends")
logger.setLevel(logging.DEBUG)

handler = RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
handler.setFormatter(formatter)

logger.addHandler(handler)
