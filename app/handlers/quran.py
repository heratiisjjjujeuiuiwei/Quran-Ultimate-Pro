
from aiogram import Router
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from app.quran import quran
from app.keyboards.quran import surah_keyboard, SURAH_NAMES
from app.storage import storage

router = Router()

AYahs_PER_PAGE = 5


def reading_keyboard(surah: int, offset: int, total: int):
    rows = []
    navigation = []

    if offset > 0:
        navigation.append(
            InlineKeyboardButton(
                text="⬅️ قبلی",
                callback_data=f"quran_page:{surah}:{offset - AYahs_PER_PAGE}"
            )
        )

    if offset + AYahs_PER_PAGE < total:
        navigation.append(
            InlineKeyboardButton(
                text="بعدی ➡️",
                callback_data=f"quran_page:{surah}:{offset + AYahs_PER_PAGE}"
            )
        )

    if navigation:
        rows.append(navigation)

    rows.append([
        InlineKeyboardButton(
            text="🔖 ذخیره نشانک",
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


async def show_surah(callback: CallbackQuery, surah: int, offset: int = 0):
    verses = quran.get_surah(surah)
    total = len(verses)

    offset = max(0, min(offset, total - 1))
    selected = verses[offset:offset + AYahs_PER_PAGE]

    text = (
        f"📖 <b>سوره {SURAH_NAMES[surah - 1]}</b>\n"
        f"شماره سوره: {surah}\n\n"
    )

    for ayah in selected:
        text += f"<b>﴿{ayah.number}﴾</b> {ayah.text}\n\n"

    text += (
        f"📄 آیات {selected[0].number} تا "
        f"{selected[-1].number} از {total}"
    )

    storage.save_progress(
        callback.from_user.id,
        surah,
        selected[-1].number
    )

    await callback.message.edit_text(
        text,
        reply_markup=reading_keyboard(surah, offset, total)
    )


@router.callback_query(lambda c: c.data == "quran_read")
async def open_quran(callback: CallbackQuery):
    await callback.answer()

    await callback.message.answer(
        "📖 <b>سوره موردنظر خود را انتخاب کنید:</b>",
        reply_markup=surah_keyboard(0)
    )


@router.callback_query(lambda c: c.data and c.data.startswith("surah_page:"))
async def change_surah_page(callback: CallbackQuery):
    page = int(callback.data.split(":")[1])

    await callback.answer()

    await callback.message.edit_reply_markup(
        reply_markup=surah_keyboard(page)
    )


@router.callback_query(lambda c: c.data and c.data.startswith("surah:"))
async def select_surah(callback: CallbackQuery):
    surah = int(callback.data.split(":")[1])

    await callback.answer()

    await show_surah(callback, surah)


@router.callback_query(lambda c: c.data and c.data.startswith("quran_page:"))
async def change_ayah_page(callback: CallbackQuery):
    _, surah, offset = callback.data.split(":")

    await callback.answer()

    await show_surah(callback, int(surah), int(offset))


@router.callback_query(lambda c: c.data == "quran_back")
async def back_to_surahs(callback: CallbackQuery):
    await callback.answer()

    await callback.message.edit_text(
        "📖 <b>سوره موردنظر خود را انتخاب کنید:</b>",
        reply_markup=surah_keyboard(0)
    )


@router.callback_query(lambda c: c.data and c.data.startswith("quran_bookmark:"))
async def save_ayah_bookmark(callback: CallbackQuery):
    _, surah, ayah = callback.data.split(":")

    storage.save_bookmark(
        callback.from_user.id,
        int(surah),
        int(ayah)
    )

    await callback.answer("🔖 نشانک ذخیره شد!", show_alert=True)
