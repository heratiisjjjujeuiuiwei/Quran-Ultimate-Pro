
from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.audio import get_surah_audio_url
from app.keyboards.quran import SURAH_NAMES


router = Router()

SURAHS_PER_PAGE = 10


# Audio surah selection keyboard
def audio_keyboard(page: int = 0):

    builder = InlineKeyboardBuilder()

    start = page * SURAHS_PER_PAGE
    end = min(start + SURAHS_PER_PAGE, 114)

    for number in range(start + 1, end + 1):

        name = SURAH_NAMES[number - 1]

        builder.button(
            text=f"{number}. {name}",
            callback_data=f"audio_surah:{number}"
        )

    if page > 0:
        builder.button(
            text="⬅️ صفحه قبل",
            callback_data=f"audio_list:{page - 1}"
        )

    if end < 114:
        builder.button(
            text="صفحه بعد ➡️",
            callback_data=f"audio_list:{page + 1}"
        )

    builder.adjust(2)

    return builder.as_markup()


# Open audio menu
@router.callback_query(F.data == "quran_audio")
async def open_audio_menu(callback: CallbackQuery):

    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "🎧 <b>تلاوت قرآن کریم</b>\n\n"
            "👤 قاری: مشاری راشد العفاسی\n"
            "📖 روایت: حفص عن عاصم\n"
            "🎵 کیفیت: فایل صوتی MP3\n\n"
            "سوره موردنظر را انتخاب کنید:",
            reply_markup=audio_keyboard(0)
        )


# Change audio list page
@router.callback_query(F.data.startswith("audio_list:"))
async def change_audio_page(callback: CallbackQuery):

    try:
        page = int(callback.data.split(":")[1])

        if not 0 <= page <= 11:
            raise ValueError

        await callback.answer()

        if callback.message:
            await callback.message.edit_reply_markup(
                reply_markup=audio_keyboard(page)
            )

    except (ValueError, IndexError):
        await callback.answer(
            "صفحه نامعتبر است.",
            show_alert=True
        )


# Play selected surah
@router.callback_query(F.data.startswith("audio_surah:"))
async def play_surah_audio(callback: CallbackQuery):

    try:
        surah = int(callback.data.split(":")[1])

        if not 1 <= surah <= 114:
            raise ValueError

    except (ValueError, IndexError):
        await callback.answer(
            "شماره سوره نامعتبر است.",
            show_alert=True
        )
        return

    await callback.answer("🎧 در حال آماده‌سازی تلاوت...")

    name = SURAH_NAMES[surah - 1]

    try:
        audio_url = get_surah_audio_url(surah)

        if callback.message:
            await callback.message.answer_audio(
                audio=audio_url,
                title=f"تلاوت سوره {name}",
                performer="مشاری راشد العفاسی",
                caption=(
                    f"🎧 <b>تلاوت سوره {name}</b>\n\n"
                    "قاری: مشاری راشد العفاسی\n"
                    "روایت: حفص عن عاصم"
                )
            )

    except Exception:
        if callback.message:
            await callback.message.answer(
                "❌ ارسال فایل صوتی با مشکل روبه‌رو شد.\n\n"
                "لطفاً کمی بعد دوباره تلاش کنید."
            )
