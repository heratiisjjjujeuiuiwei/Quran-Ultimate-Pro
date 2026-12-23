from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.storage import storage
from app.quran import quran
from app.keyboards.quran import SURAH_NAMES


router = Router()


@router.callback_query(F.data == "reading_progress")
async def show_reading_progress(callback: CallbackQuery):

    await callback.answer()

    user_id = callback.from_user.id
    progress = storage.get_progress(user_id)

    if not progress:
        if callback.message:
            await callback.message.answer(
                "📖 <b>ادامه مطالعه</b>\n\n"
                "هنوز پیشرفت مطالعه‌ای برای شما ثبت نشده است.\n"
                "ابتدا مطالعه قرآن را آغاز کنید."
            )
        return

    surah = progress["surah"]
    ayah_number = progress["ayah"]

    try:
        ayah = quran.get_ayah(surah, ayah_number)
        surah_name = SURAH_NAMES[surah - 1]

    except (ValueError, IndexError, KeyError):
        if callback.message:
            await callback.message.answer(
                "❌ اطلاعات پیشرفت مطالعه معتبر نیست."
            )
        return

    builder = InlineKeyboardBuilder()

    builder.button(
        text="📖 ادامه از این آیه",
        callback_data=f"progress_open:{surah}:{ayah_number}"
    )

    response = (
        "📖 <b>آخرین وضعیت مطالعه شما</b>\n\n"
        f"سوره: <b>{surah_name}</b>\n"
        f"آخرین آیه: <b>{ayah_number}</b>\n\n"
        f"{ayah.text}"
    )

    if callback.message:
        await callback.message.answer(
            response,
            reply_markup=builder.as_markup()
        )


@router.callback_query(F.data.startswith("progress_open:"))
async def open_reading_progress(callback: CallbackQuery):

    await callback.answer()

    try:
        _, surah_text, ayah_text = callback.data.split(":")

        surah = int(surah_text)
        ayah_number = int(ayah_text)

        ayah = quran.get_ayah(surah, ayah_number)
        surah_name = SURAH_NAMES[surah - 1]

        response = (
            "📖 <b>ادامه مطالعه قرآن</b>\n\n"
            f"سوره: {surah_name}\n"
            f"آیه: {ayah_number}\n\n"
            f"{ayah.text}"
        )

        if callback.message:
            await callback.message.answer(response)

    except (ValueError, IndexError):
        if callback.message:
            await callback.message.answer(
                "❌ آیه موردنظر پیدا نشد."
            )
