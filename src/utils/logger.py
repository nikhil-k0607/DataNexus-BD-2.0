import logging

from config.settings import LOG_DIR


def get_logger(name):

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )

        console = logging.StreamHandler()

        file_handler = logging.FileHandler(
            LOG_DIR / "datanexus.log"
        )

        console.setFormatter(formatter)
        file_handler.setFormatter(formatter)

        logger.addHandler(console)
        logger.addHandler(file_handler)
        logger.propagate = False

    return logger
