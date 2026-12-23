import asyncio
import logging

from app.bot import create_bot
from app.logging_config import setup_logging


async def main():

    setup_logging()

    logger = logging.getLogger("quran_bot")

    bot, dispatcher, config = create_bot()

    logger.info("Quran Ultimate Pro is starting...")

    try:
        await dispatcher.start_polling(
            bot,
            allowed_updates=dispatcher.resolve_used_update_types()
        )

    except Exception:
        logger.exception("Bot stopped because of an unexpected error.")
        raise

    finally:
        await bot.session.close()
        logger.info("Bot session closed.")


if __name__ == "__main__":
    asyncio.run(main())
