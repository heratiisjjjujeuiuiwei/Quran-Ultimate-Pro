
from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.translations import get_surah_translation
from app.keyboards.quran import SURAH_NAMES


router = Router()

AYahs_PER_PAGE = 5
SURAHS_PER_PAGE = 20


# Surah selection keyboard
def translation_surah_keyboard(page: int = 0):

    builder = InlineKeyboardBuilder()

    start = page * SURAHS_PER_PAGE
    end = min(start + SURAHS_PER_PAGE, 114)

    for number in range(start + 1, end + 1):

        builder.button(
            text=f"{number}. {SURAH_NAMES[number - 1]}",
            callback_data=f"tr_surah:{number}"
        )

    if page > 0:
        builder.button(
            text="⬅️ قبلی",
            callback_data=f"tr_surah_list:{page - 1}"
        )

    if end < 114:
        builder.button(
            text="بعدی ➡️",
            callback_data=f"tr_surah_list:{page + 1}"
        )

    builder.adjust(2)

    return builder.as_markup()


# Translation page keyboard
def translation_keyboard(
    surah: int,
    page: int,
    total: int
):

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


# Open translation menu
@router.callback_query(F.data == "translation_fa")
async def choose_translation_surah(
    callback: CallbackQuery
):

    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "🌍 <b>ترجمه فارسی / دری قرآن کریم</b>\n\n"
            "سوره موردنظر را انتخاب کنید:",
            reply_markup=translation_surah_keyboard(0)
        )


# Change surah list page
@router.callback_query(F.data.startswith("tr_surah_list:"))
async def change_translation_surah_page(
    callback: CallbackQuery
):

    try:
        page = int(callback.data.split(":")[1])

        if not 0 <= page <= 5:
            raise ValueError

        await callback.answer()

        if callback.message:
            await callback.message.edit_reply_markup(
                reply_markup=translation_surah_keyboard(page)
            )

    except (ValueError, IndexError):
        await callback.answer(
            "صفحه نامعتبر است.",
            show_alert=True
        )


# Send one translation page
async def send_translation_page(
    callback: CallbackQuery,
    surah: int,
    verses: list[dict],
    page: int
):

    if not 1 <= surah <= 114:
        return

    total = len(verses)
    max_page = (total - 1) // AYahs_PER_PAGE

    if total == 0 or not 0 <= page <= max_page:
        await callback.answer(
            "این صفحه وجود ندارد.",
            show_alert=True
        )
        return

    start = page * AYahs_PER_PAGE

    selected = verses[
        start:start + AYahs_PER_PAGE
    ]

    surah_name = SURAH_NAMES[surah - 1]

    text = (
        "🌍 <b>ترجمه فارسی / دری</b>\n"
        f"📖 سوره: {surah_name}\n"
        f"📄 صفحه: {page + 1} از {max_page + 1}\n\n"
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
        total
    )

    if callback.message:
        await callback.message.edit_text(
            text,
            reply_markup=keyboard
        )


# Select surah
@router.callback_query(F.data.startswith("tr_surah:"))
async def show_translation(
    callback: CallbackQuery
):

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

    await callback.answer()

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
                "❌ دریافت ترجمه با مشکل روبه‌رو شد.\n"
                "لطفاً بعداً دوباره تلاش کنید."
            )


# Change translation page
@router.callback_query(F.data.startswith("tr_page:"))
async def change_translation_page(
    callback: CallbackQuery
):

    try:
        _, surah_text, page_text = callback.data.split(":")

        surah = int(surah_text)
        page = int(page_text)

        if not 1 <= surah <= 114 or page < 0:
            raise ValueError

    except (ValueError, IndexError):
        await callback.answer(
            "اطلاعات صفحه نامعتبر است.",
            show_alert=True
        )
        return

    await callback.answer()

    try:
        verses = await get_surah_translation(surah)

        if not verses:
            if callback.message:
                await callback.message.answer(
                    "ترجمه در دسترس نیست."
                )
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
