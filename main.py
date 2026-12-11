from pathlib import Path

from utils.configure_logging import configure_logging
from utils.business_bot import BusinessBot

import asyncio
import logging


BASE_DIR = Path(__file__).resolve().parent

configure_logging(BASE_DIR / "logs")
logger = logging.getLogger(__name__)


def main():
    business_bot = BusinessBot(BASE_DIR)

    try:
        asyncio.run(business_bot.run())

    except KeyboardInterrupt:
        logger.info("Bot was stopped by KeyboardInterrupt")
        return 0

    except RuntimeError as e:
        logging.exception(e)
        return 1

if  __name__ == "__main__":
    main()