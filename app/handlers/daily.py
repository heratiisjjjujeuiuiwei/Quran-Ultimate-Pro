
import html
import logging

from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.daily import get_daily_ayah
from app.keyboards.quran import SURAH_NAMES


router = Router()
logger = logging.getLogger(__name__)


@router.callback_query(F.data == "daily_ayah")
async def show_daily_ayah(callback: CallbackQuery):

    await callback.answer()

    try:
        ayah = get_daily_ayah()

        surah_name = SURAH_NAMES[ayah.surah - 1]
        ayah_text = html.escape(ayah.text)

        response = (
            "✨ <b>آیه روز</b>\n\n"
            f"📖 <b>سوره:</b> {surah_name}\n"
            f"🔢 <b>شماره آیه:</b> {ayah.number}\n\n"
            "📜 <b>متن آیه:</b>\n"
            f"{ayah_text}\n\n"
            "🌙 امیدواریم این آیه چراغ راه زندگی شما باشد."
        )

        await callback.message.answer(response)

    except Exception:
        logger.exception("Failed to display daily ayah")

        if callback.message:
            await callback.message.answer(
                "❌ دریافت آیه روز با مشکل روبه‌رو شد.\n\n"
                "لطفاً کمی بعد دوباره تلاش کنید."
            )
