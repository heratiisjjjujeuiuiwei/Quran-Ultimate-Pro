
import logging
import sys


def setup_logging():

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
        handlers=[
            logging.StreamHandler(sys.stdout)
        ],
        force=True,
    )

    # Telegram framework logs
    logging.getLogger("aiogram").setLevel(logging.INFO)

    # Network request logs
    logging.getLogger("aiohttp").setLevel(logging.WARNING)

    # Reduce unnecessary HTTP client logs
    logging.getLogger("asyncio").setLevel(logging.WARNING)

    # Keep application logs visible
    logging.getLogger("quran_bot").setLevel(logging.INFO)
