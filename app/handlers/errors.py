import logging

from aiogram import Router
from aiogram.types import ErrorEvent


router = Router()

logger = logging.getLogger(__name__)


@router.errors()
async def global_error_handler(event: ErrorEvent):

    logger.error(
        "Unhandled update error",
        exc_info=(
            type(event.exception),
            event.exception,
            event.exception.__traceback__,
        )
    )

    try:
        if event.update.message:
            await event.update.message.answer(
                "❌ هنگام پردازش درخواست شما مشکلی رخ داد.\n"
                "لطفاً دوباره تلاش کنید."
            )

        elif event.update.callback_query:
            await event.update.callback_query.answer(
                "❌ مشکلی رخ داد. دوباره تلاش کنید.",
                show_alert=True
            )

    except Exception:
        logger.exception("Failed to send error notification")

    return True
