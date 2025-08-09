import logging
from logging.handlers import RotatingFileHandler
from config import LOG_FILE


def setup_logger(name: str = "fashion"):
    """
    Sets up a logger with both stream and file handlers.
    Avoids adding duplicate handlers if already configured.
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # Avoids adding handlers multiple times

    logger.setLevel(logging.DEBUG)

    # Define a standard format for log messages
    fmt = logging.Formatter(
        "%(asctime)s %(levelname)s [%(name)s:%(lineno)d] %(message)s"
    )

    # Stream handler for console output (INFO level)
    sh = logging.StreamHandler()
    sh.setLevel(logging.INFO)
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    # Rotating file handler for persistent logs (DEBUG level)
    fh = RotatingFileHandler(LOG_FILE, maxBytes=2_000_000, backupCount=5)
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    return logger
