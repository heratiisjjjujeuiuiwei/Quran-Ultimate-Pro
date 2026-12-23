from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.storage import storage
from app.quran import quran
from app.keyboards.quran import SURAH_NAMES


router = Router()


@router.callback_query(F.data == "bookmarks")
async def show_bookmarks(callback: CallbackQuery):

    await callback.answer()

    user_id = callback.from_user.id
    bookmarks = storage.get_bookmarks(user_id)

    if not bookmarks:
        if callback.message:
            await callback.message.answer(
                "⭐ <b>نشانک‌های من</b>\n\n"
                "هنوز هیچ آیه‌ای را نشانک‌گذاری نکرده‌اید."
            )
        return

    builder = InlineKeyboardBuilder()

    response = "⭐ <b>نشانک‌های ذخیره‌شده شما</b>\n\n"

    for index, item in enumerate(bookmarks, start=1):

        surah = item["surah"]
        ayah = item["ayah"]

        surah_name = SURAH_NAMES[surah - 1]

        response += (
            f"{index}. 📖 {surah_name}\n"
            f"🔢 آیه {ayah}\n\n"
        )

        builder.button(
            text=f"{surah_name} - آیه {ayah}",
            callback_data=f"bookmark_open:{surah}:{ayah}"
        )

    builder.adjust(1)

    if callback.message:
        await callback.message.answer(
            response,
            reply_markup=builder.as_markup()
        )


@router.callback_query(F.data.startswith("bookmark_open:"))
async def open_bookmark(callback: CallbackQuery):

    await callback.answer()

    try:
        _, surah_text, ayah_text = callback.data.split(":")

        surah = int(surah_text)
        ayah_number = int(ayah_text)

        ayah = quran.get_ayah(surah, ayah_number)

        surah_name = SURAH_NAMES[surah - 1]

        response = (
            "⭐ <b>آیه نشانک‌گذاری‌شده</b>\n\n"
            f"📖 سوره: {surah_name}\n"
            f"🔢 آیه: {ayah_number}\n\n"
            f"{ayah.text}"
        )

        if callback.message:
            await callback.message.answer(response)

    except (ValueError, IndexError):
        if callback.message:
            await callback.message.answer(
                "❌ آیه موردنظر پیدا نشد."
            )
