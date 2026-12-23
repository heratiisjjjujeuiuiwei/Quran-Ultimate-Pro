
from aiogram import Router, F
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

from app.quran import quran
from app.keyboards.quran import surah_keyboard, SURAH_NAMES
from app.storage import storage


router = Router()

AYAHS_PER_PAGE = 5


def reading_keyboard(
    surah: int,
    offset: int,
    total: int
) -> InlineKeyboardMarkup:

    rows = []
    navigation = []

    # Previous page
    if offset > 0:
        navigation.append(
            InlineKeyboardButton(
                text="⬅️ قبلی",
                callback_data=(
                    f"quran_page:{surah}:"
                    f"{max(0, offset - AYAHS_PER_PAGE)}"
                )
            )
        )

    # Next page
    if offset + AYAHS_PER_PAGE < total:
        navigation.append(
            InlineKeyboardButton(
                text="بعدی ➡️",
                callback_data=(
                    f"quran_page:{surah}:"
                    f"{offset + AYAHS_PER_PAGE}"
                )
            )
        )

    if navigation:
        rows.append(navigation)

    # Bookmark first ayah on current page
    rows.append([
        InlineKeyboardButton(
            text="🔖 ذخیره آیه اول این صفحه",
            callback_data=f"quran_bookmark:{surah}:{offset + 1}"
        )
    ])

    # Back to surah selection
    rows.append([
        InlineKeyboardButton(
            text="📚 انتخاب سوره",
            callback_data="quran_back"
        )
    ])

    return InlineKeyboardMarkup(
        inline_keyboard=rows
    )


async def show_surah(
    callback: CallbackQuery,
    surah: int,
    offset: int = 0
):

    if not 1 <= surah <= 114:
        await callback.answer(
            "شماره سوره نامعتبر است.",
            show_alert=True
        )
        return

    verses = quran.get_surah(surah)
    total = len(verses)

    if total == 0:
        await callback.answer(
            "آیات این سوره در دسترس نیستند.",
            show_alert=True
        )
        return

    # Keep offset inside valid range
    offset = max(0, min(offset, total - 1))

    # Select current page
    selected = verses[
        offset:offset + AYAHS_PER_PAGE
    ]

    if not selected:
        await callback.answer(
            "این صفحه وجود ندارد.",
            show_alert=True
        )
        return

    surah_name = SURAH_NAMES[surah - 1]

    text = (
        f"📖 <b>سوره {surah_name}</b>\n"
        f"شماره سوره: {surah}\n\n"
    )

    for ayah in selected:
        text += (
            f"<b>﴿{ayah.number}﴾</b> "
            f"{ayah.text}\n\n"
        )

    text += (
        f"📄 آیات {selected[0].number} تا "
        f"{selected[-1].number} از {total}"
    )

    # Save reading progress in temporary memory
    storage.save_progress(
        callback.from_user.id,
        surah,
        selected[-1].number
    )

    if callback.message:
        await callback.message.edit_text(
            text,
            reply_markup=reading_keyboard(
                surah,
                offset,
                total
            )
        )


# Open Quran
@router.callback_query(F.data == "quran_read")
async def open_quran(callback: CallbackQuery):

    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "📖 <b>سوره موردنظر خود را انتخاب کنید:</b>",
            reply_markup=surah_keyboard(0)
        )


# Change surah selection page
@router.callback_query(F.data.startswith("surah_page:"))
async def change_surah_page(callback: CallbackQuery):

    try:
        page = int(callback.data.split(":")[1])

        if page < 0:
            raise ValueError

        await callback.answer()

        if callback.message:
            await callback.message.edit_reply_markup(
                reply_markup=surah_keyboard(page)
            )

    except (ValueError, IndexError):
        await callback.answer(
            "صفحه نامعتبر است.",
            show_alert=True
        )


# Select a surah
@router.callback_query(F.data.startswith("surah:"))
async def select_surah(callback: CallbackQuery):

    try:
        surah = int(callback.data.split(":")[1])

        await callback.answer()

        await show_surah(
            callback,
            surah,
            0
        )

    except (ValueError, IndexError):
        await callback.answer(
            "شماره سوره نامعتبر است.",
            show_alert=True
        )


# Navigate between ayah pages
@router.callback_query(F.data.startswith("quran_page:"))
async def change_ayah_page(callback: CallbackQuery):

    try:
        _, surah_text, offset_text = callback.data.split(":")

        surah = int(surah_text)
        offset = int(offset_text)

        if offset < 0:
            raise ValueError

        await callback.answer()

        await show_surah(
            callback,
            surah,
            offset
        )

    except (ValueError, IndexError):
        await callback.answer(
            "اطلاعات صفحه نامعتبر است.",
            show_alert=True
        )


# Back to surah selection
@router.callback_query(F.data == "quran_back")
async def back_to_surahs(callback: CallbackQuery):

    await callback.answer()

    if callback.message:
        await callback.message.edit_text(
            "📖 <b>سوره موردنظر خود را انتخاب کنید:</b>",
            reply_markup=surah_keyboard(0)
        )


# Save bookmark
@router.callback_query(F.data.startswith("quran_bookmark:"))
async def save_ayah_bookmark(callback: CallbackQuery):

    try:
        _, surah_text, ayah_text = callback.data.split(":")

        surah = int(surah_text)
        ayah_number = int(ayah_text)

        # Validate ayah
        ayah = quran.get_ayah(
            surah,
            ayah_number
        )

        storage.save_bookmark(
            callback.from_user.id,
            surah,
            ayah.number
        )

        await callback.answer(
            "🔖 آیه با موفقیت نشانک‌گذاری شد!",
            show_alert=True
        )

    except (ValueError, IndexError):
        await callback.answer(
            "آیه موردنظر معتبر نیست.",
            show_alert=True
        )
