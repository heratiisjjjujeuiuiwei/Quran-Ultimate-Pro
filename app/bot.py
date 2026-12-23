
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from app.config import load_config
from app.middlewares.rate_limit import RateLimitMiddleware

from app.handlers.errors import router as errors_router
from app.handlers.common import router as common_router
from app.handlers.start import router as start_router
from app.handlers.quran import router as quran_router
from app.handlers.search import router as search_router
from app.handlers.translations import router as translations_router
from app.handlers.audio import router as audio_router
from app.handlers.tafsir import router as tafsir_router
from app.handlers.daily import router as daily_router
from app.handlers.bookmarks import router as bookmarks_router
from app.handlers.progress import router as progress_router
from app.handlers.owner import router as owner_router
from app.handlers.menu import router as menu_router


def create_bot():

    config = load_config()

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML
        ),
    )

    dispatcher = Dispatcher()

    # Separate rate limits
    dispatcher.message.middleware(
        RateLimitMiddleware(
            message_cooldown=1.0,
            callback_cooldown=0.4
        )
    )

    dispatcher.callback_query.middleware(
        RateLimitMiddleware(
            message_cooldown=1.0,
            callback_cooldown=0.4
        )
    )

    # Error handling
    dispatcher.include_router(errors_router)

    # Main handlers
    dispatcher.include_router(common_router)
    dispatcher.include_router(start_router)
    dispatcher.include_router(quran_router)
    dispatcher.include_router(search_router)
    dispatcher.include_router(translations_router)
    dispatcher.include_router(audio_router)
    dispatcher.include_router(tafsir_router)
    dispatcher.include_router(daily_router)
    dispatcher.include_router(bookmarks_router)
    dispatcher.include_router(progress_router)
    dispatcher.include_router(owner_router)

    # Must be last
    dispatcher.include_router(menu_router)

    return bot, dispatcher, config
