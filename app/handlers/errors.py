
import logging

from aiogram import Router
from aiogram.types import ErrorEvent


router = Router()

logger = logging.getLogger(__name__)


@router.errors()
async def global_error_handler(event: ErrorEvent):

    exception = event.exception

    logger.error(
        "Unhandled update error: %s",
        exception,
        exc_info=(
            type(exception),
            exception,
            exception.__traceback__,
        )
    )

    update = event.update

    try:

        # Message errors
        if update.message:

            await update.message.answer(
                "❌ هنگام پردازش درخواست شما مشکلی رخ داد.\n\n"
                "لطفاً دوباره تلاش کنید."
            )

        # Edited message errors
        elif update.edited_message:

            await update.edited_message.answer(
                "❌ پردازش پیام ویرایش‌شده ناموفق بود."
            )

        # Callback errors
        elif update.callback_query:

            callback = update.callback_query

            await callback.answer(
                "❌ مشکلی رخ داد.\n"
                "لطفاً دوباره تلاش کنید.",
                show_alert=True
            )

        # Inline query errors
        elif update.inline_query:

            await update.inline_query.answer(
                results=[],
                cache_time=1,
                is_personal=True
            )

        # Other update types
        else:

            logger.warning(
                "Error occurred for an unsupported update type."
            )

    except Exception:

        logger.exception(
            "Failed to notify user about the error."
        )

    return True
