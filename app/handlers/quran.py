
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

    rows.append([
        InlineKeyboardButton(
            text="🔖 ذخیره آیه اول این صفحه",
            callback_data=f"quran_bookmark:{surah}:{offset + 1}"
        )
    ])

    rows.append([
        InlineKeyboardButton(
            text="📚 انتخاب سوره",
            callback_data="quran_back"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=rows)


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

    try:
        verses = quran.get_surah(surah)
    except ValueError:
        await callback.answer(
            "سوره پیدا نشد.",
            show_alert=True
        )
        return

    total = len(verses)

    if total == 0:
        await callback.answer(
            "آیات این سوره در دسترس نیستند.",
            show_alert=True
        )
        return

    offset = max(0, min(offset, total - 1))

    # Align offset to the beginning of a page
    offset = (offset // AYAHS_PER_PAGE) * AYAHS_PER_PAGE

    selected = verses[offset:offset + AYAHS_PER_PAGE]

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


@router.callback_query(F.data == "quran_read")
async def open_quran(callback: CallbackQuery):

    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "📖 <b>سوره موردنظر خود را انتخاب کنید:</b>",
            reply_markup=surah_keyboard(0)
        )


@router.callback_query(F.data.startswith("surah_page:"))
async def change_surah_page(callback: CallbackQuery):

    try:
        page = int(callback.data.split(":")[1])

        if not 0 <= page <= 5:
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


@router.callback_query(F.data.startswith("quran_page:"))
async def change_ayah_page(callback: CallbackQuery):

    try:
        _, surah_text, offset_text = callback.data.split(":")

        surah = int(surah_text)
        offset = int(offset_text)

        if not 1 <= surah <= 114 or offset < 0:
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


@router.callback_query(F.data == "quran_back")
async def back_to_surahs(callback: CallbackQuery):

    await callback.answer()

    if callback.message:
        await callback.message.edit_text(
            "📖 <b>سوره موردنظر خود را انتخاب کنید:</b>",
            reply_markup=surah_keyboard(0)
        )


@router.callback_query(F.data.startswith("quran_bookmark:"))
async def save_ayah_bookmark(callback: CallbackQuery):

    try:
        _, surah_text, ayah_text = callback.data.split(":")

        surah = int(surah_text)
        ayah_number = int(ayah_text)

        ayah = quran.get_ayah(surah, ayah_number)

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


@router.callback_query(F.data.startswith("progress_open:"))
async def continue_reading(callback: CallbackQuery):

    try:
        _, surah_text, ayah_text = callback.data.split(":")

        surah = int(surah_text)
        ayah_number = int(ayah_text)

        quran.get_ayah(surah, ayah_number)

        progress = storage.get_progress(
            callback.from_user.id
        )

        if not progress or (
            progress["surah"] != surah
            or progress["ayah"] != ayah_number
        ):
            await callback.answer(
                "اطلاعات پیشرفت تغییر کرده است.",
                show_alert=True
            )
            return

        await callback.answer()

        # Convert ayah number to zero-based page offset
        offset = ((ayah_number - 1) // AYAHS_PER_PAGE) * AYAHS_PER_PAGE

        await show_surah(
            callback,
            surah,
            offset
        )

    except (ValueError, IndexError, KeyError):
        await callback.answer(
            "آیه موردنظر پیدا نشد.",
            show_alert=True
        )
