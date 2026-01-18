import logging
from logging.handlers import RotatingFileHandler


# Creates and sets up logger for webscraping
def setup_logger(
    name="scraper",
    debug_log="logs/debug.log",
    warn_log="logs/warnings.log",
    time_format="%Y-%m-%d %H:%M:%S"
):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    if not logger.handlers:
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt=time_format
        )

        # Debug file handler
        debug_handler = RotatingFileHandler(
            debug_log, maxBytes=10_000_000, backupCount=5)
        debug_handler.setLevel(logging.DEBUG)
        debug_handler.setFormatter(formatter)

        # Warnings and above file handler
        warn_handler = RotatingFileHandler(
            warn_log, maxBytes=2_000_000, backupCount=3)
        warn_handler.setLevel(logging.WARNING)
        warn_handler.setFormatter(formatter)

        # Print to Console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(message)s',
            datefmt=time_format
        ))

        # Add handlers
        logger.addHandler(debug_handler)
        logger.addHandler(warn_handler)
        logger.addHandler(console_handler)

    return logger
