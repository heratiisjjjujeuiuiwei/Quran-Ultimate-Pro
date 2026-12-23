from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.audio import get_surah_audio_url
from app.keyboards.quran import SURAH_NAMES


router = Router()

SURAHS_PER_PAGE = 10


def audio_keyboard(page: int):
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


@router.callback_query(F.data == "quran_audio")
async def open_audio_menu(callback: CallbackQuery):

    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "🎧 <b>تلاوت قرآن کریم</b>\n\n"
            "قاری: مشاری راشد العفاسی\n"
            "روایت: حفص عن عاصم\n\n"
            "سوره موردنظر را انتخاب کنید:",
            reply_markup=audio_keyboard(0)
        )


@router.callback_query(F.data.startswith("audio_list:"))
async def change_audio_page(callback: CallbackQuery):

    await callback.answer()

    page = int(callback.data.split(":")[1])

    if callback.message:
        await callback.message.edit_reply_markup(
            reply_markup=audio_keyboard(page)
        )


@router.callback_query(F.data.startswith("audio_surah:"))
async def play_surah_audio(callback: CallbackQuery):

    await callback.answer()

    surah = int(callback.data.split(":")[1])

    if not 1 <= surah <= 114:
        if callback.message:
            await callback.message.answer(
                "شماره سوره نامعتبر است."
            )
        return

    name = SURAH_NAMES[surah - 1]
    audio_url = get_surah_audio_url(surah)

    if callback.message:
        await callback.message.answer_audio(
            audio=audio_url,
            title=f"تلاوت سوره {name}",
            performer="مشاری راشد العفاسی",
            caption=f"🎧 تلاوت سوره {name}"
        )
