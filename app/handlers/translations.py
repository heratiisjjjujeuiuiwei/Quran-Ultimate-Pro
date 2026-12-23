
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.translations import (
    get_surah_translation,
    get_ayah_translation,
)
from app.keyboards.quran import SURAH_NAMES


router = Router()

AYahs_PER_PAGE = 5


def translation_keyboard(surah: int, page: int, total: int):
    builder = InlineKeyboardBuilder()

    start = page * AYahs_PER_PAGE
    end = min(start + AYahs_PER_PAGE, total)

    if page > 0:
        builder.button(
            text="⬅️ صفحه قبل",
            callback_data=f"tr_page:{surah}:{page - 1}"
        )

    if end < total:
        builder.button(
            text="صفحه بعد ➡️",
            callback_data=f"tr_page:{surah}:{page + 1}"
        )

    builder.button(
        text="🔙 انتخاب سوره",
        callback_data="translation_fa"
    )

    builder.adjust(2, 1)

    return builder.as_markup()


@router.callback_query(F.data == "translation_fa")
async def choose_translation_surah(callback: CallbackQuery):

    builder = InlineKeyboardBuilder()

    for number, name in enumerate(SURAH_NAMES, start=1):
        builder.button(
            text=f"{number}. {name}",
            callback_data=f"tr_surah:{number}"
        )

    builder.adjust(3)

    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "📖 سوره موردنظر را برای مشاهده ترجمه فارسی / دری انتخاب کنید:",
            reply_markup=builder.as_markup()
        )


@router.callback_query(F.data.startswith("tr_surah:"))
async def show_translation(callback: CallbackQuery):

    await callback.answer()

    surah = int(callback.data.split(":")[1])

    try:
        verses = await get_surah_translation(surah)

        if not verses:
            if callback.message:
                await callback.message.answer(
                    "ترجمه این سوره در دسترس نیست."
                )
            return

        await send_translation_page(
            callback,
            surah,
            verses,
            0
        )

    except Exception:
        if callback.message:
            await callback.message.answer(
                "❌ دریافت ترجمه با مشکل روبه‌رو شد. لطفاً بعداً تلاش کنید."
            )


async def send_translation_page(
    callback: CallbackQuery,
    surah: int,
    verses: list[dict],
    page: int
):

    start = page * AYahs_PER_PAGE
    selected = verses[start:start + AYahs_PER_PAGE]

    surah_name = SURAH_NAMES[surah - 1]

    text = (
        f"📖 <b>ترجمه فارسی / دری</b>\n"
        f"سوره: {surah_name}\n\n"
    )

    for verse in selected:
        number = verse.get("aya", "?")
        translation = verse.get("translation", "")

        text += (
            f"🔹 <b>آیه {number}</b>\n"
            f"{translation}\n\n"
        )

    keyboard = translation_keyboard(
        surah,
        page,
        len(verses)
    )

    if callback.message:
        await callback.message.answer(
            text,
            reply_markup=keyboard
        )


@router.callback_query(F.data.startswith("tr_page:"))
async def change_translation_page(callback: CallbackQuery):

    await callback.answer()

    _, surah_text, page_text = callback.data.split(":")

    surah = int(surah_text)
    page = int(page_text)

    try:
        verses = await get_surah_translation(surah)

        if not verses:
            return

        await send_translation_page(
            callback,
            surah,
            verses,
            page
        )

    except Exception:
        if callback.message:
            await callback.message.answer(
                "❌ دریافت صفحه ترجمه ناموفق بود."
            )
