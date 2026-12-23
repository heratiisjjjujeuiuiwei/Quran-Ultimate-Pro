from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.daily import get_daily_ayah
from app.keyboards.quran import SURAH_NAMES


router = Router()


@router.callback_query(F.data == "daily_ayah")
async def show_daily_ayah(callback: CallbackQuery):

    await callback.answer()

    try:
        ayah = get_daily_ayah()

        surah_name = SURAH_NAMES[ayah.surah - 1]

        response = (
            "🌟 <b>آیه روز</b>\n\n"
            f"📖 سوره: <b>{surah_name}</b>\n"
            f"🔢 شماره آیه: <b>{ayah.number}</b>\n\n"
            f"{ayah.text}\n\n"
            "🤲 امیدواریم این آیه مایه آرامش و هدایت شما باشد."
        )

        if callback.message:
            await callback.message.answer(response)

    except Exception:
        if callback.message:
            await callback.message.answer(
                "❌ دریافت آیه روز با مشکل روبه‌رو شد."
            )
