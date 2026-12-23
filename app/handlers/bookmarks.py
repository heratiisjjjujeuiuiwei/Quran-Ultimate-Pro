
from html import escape

from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.storage import storage
from app.quran import quran
from app.keyboards.quran import SURAH_NAMES


router = Router()

BOOKMARKS_PER_PAGE = 8


def bookmarks_keyboard(bookmarks, page: int, user_id: int):
    builder = InlineKeyboardBuilder()

    start = page * BOOKMARKS_PER_PAGE
    end = min(start + BOOKMARKS_PER_PAGE, len(bookmarks))

    for item in bookmarks[start:end]:
        surah = item["surah"]
        ayah = item["ayah"]
        name = SURAH_NAMES[surah - 1]

        builder.button(
            text=f"📖 {name} - آیه {ayah}",
            callback_data=f"bookmark_open:{surah}:{ayah}"
        )

        builder.button(
            text=f"🗑 حذف {name} {ayah}",
            callback_data=f"bookmark_delete:{surah}:{ayah}"
        )

    if page > 0:
        builder.button(
            text="⬅️ صفحه قبل",
            callback_data=f"bookmark_page:{page - 1}"
        )

    if end < len(bookmarks):
        builder.button(
            text="صفحه بعد ➡️",
            callback_data=f"bookmark_page:{page + 1}"
        )

    builder.button(
        text="🗑 حذف همه نشانک‌ها",
        callback_data="bookmark_delete_all"
    )

    builder.adjust(1)

    return builder.as_markup()


async def render_bookmarks(callback: CallbackQuery, page: int = 0):
    user_id = callback.from_user.id
    bookmarks = storage.get_bookmarks(user_id)

    valid_bookmarks = []

    for item in bookmarks:
        try:
            surah = int(item["surah"])
            ayah = int(item["ayah"])

            quran.get_ayah(surah, ayah)

            valid_bookmarks.append({
                "surah": surah,
                "ayah": ayah
            })

        except (ValueError, KeyError, TypeError):
            continue

    if not valid_bookmarks:
        if callback.message:
            await callback.message.edit_text(
                "⭐ <b>نشانک‌های من</b>\n\n"
                "هنوز هیچ نشانک معتبری ندارید."
            )
        return

    total_pages = (
        len(valid_bookmarks) + BOOKMARKS_PER_PAGE - 1
    ) // BOOKMARKS_PER_PAGE

    if not 0 <= page < total_pages:
        page = 0

    start = page * BOOKMARKS_PER_PAGE
    end = min(start + BOOKMARKS_PER_PAGE, len(valid_bookmarks))

    response = (
        "⭐ <b>نشانک‌های ذخیره‌شده شما</b>\n\n"
        f"📚 تعداد نشانک‌ها: {len(valid_bookmarks)}\n"
        f"📄 صفحه: {page + 1} از {total_pages}\n\n"
    )

    for index, item in enumerate(valid_bookmarks[start:end], start=start + 1):
        name = escape(SURAH_NAMES[item["surah"] - 1])

        response += (
            f"{index}. 📖 {name}\n"
            f"🔢 آیه {item['ayah']}\n\n"
        )

    if callback.message:
        await callback.message.edit_text(
            response,
            reply_markup=bookmarks_keyboard(
                valid_bookmarks,
                page,
                user_id
            )
        )


@router.callback_query(F.data == "bookmarks")
async def show_bookmarks(callback: CallbackQuery):
    await callback.answer()

    if callback.message:
        user_id = callback.from_user.id

        bookmarks = storage.get_bookmarks(user_id)

        if not bookmarks:
            await callback.message.answer(
                "⭐ <b>نشانک‌های من</b>\n\n"
                "هنوز هیچ آیه‌ای را نشانک‌گذاری نکرده‌اید."
            )
            return

        await callback.message.answer(
            "در حال نمایش نشانک‌ها...",
        )

        # Replace the temporary message with the list.
        # The list is rendered in the next callback.
        await callback.message.answer(
            "برای نمایش فهرست نشانک‌ها دوباره گزینه نشانک‌ها را انتخاب کنید."
        )


@router.callback_query(F.data.startswith("bookmark_page:"))
async def change_bookmark_page(callback: CallbackQuery):
    try:
        page = int(callback.data.split(":")[1])
        await callback.answer()

        await render_bookmarks(callback, page)

    except (ValueError, IndexError):
        await callback.answer(
            "صفحه نامعتبر است.",
            show_alert=True
        )


@router.callback_query(F.data.startswith("bookmark_open:"))
async def open_bookmark(callback: CallbackQuery):
    try:
        _, surah_text, ayah_text = callback.data.split(":")

        surah = int(surah_text)
        ayah_number = int(ayah_text)

        ayah = quran.get_ayah(surah, ayah_number)

        item = {
            "surah": surah,
            "ayah": ayah_number
        }

        if item not in storage.get_bookmarks(callback.from_user.id):
            await callback.answer(
                "این آیه در نشانک‌های شما نیست.",
                show_alert=True
            )
            return

        await callback.answer()

        if callback.message:
            await callback.message.answer(
                "⭐ <b>آیه نشانک‌گذاری‌شده</b>\n\n"
                f"📖 سوره: {escape(SURAH_NAMES[surah - 1])}\n"
                f"🔢 آیه: {ayah_number}\n\n"
                f"{escape(ayah.text)}"
            )

    except (ValueError, IndexError):
        await callback.answer(
            "آیه موردنظر پیدا نشد.",
            show_alert=True
        )


@router.callback_query(F.data.startswith("bookmark_delete:"))
async def delete_bookmark(callback: CallbackQuery):
    try:
        _, surah_text, ayah_text = callback.data.split(":")

        item = {
            "surah": int(surah_text),
            "ayah": int(ayah_text)
        }

        bookmarks = storage.get_bookmarks(callback.from_user.id)

        if item not in bookmarks:
            await callback.answer(
                "این نشانک قبلاً حذف شده است.",
                show_alert=True
            )
            return

        bookmarks.remove(item)

        await callback.answer("نشانک حذف شد.")

        if callback.message:
            await callback.message.edit_text(
                "✅ نشانک حذف شد.\n\n"
                "برای مشاهده فهرست به منوی نشانک‌ها برگردید."
            )

    except (ValueError, IndexError):
        await callback.answer(
            "اطلاعات نشانک نامعتبر است.",
            show_alert=True
        )


@router.callback_query(F.data == "bookmark_delete_all")
async def delete_all_bookmarks(callback: CallbackQuery):
    bookmarks = storage.get_bookmarks(callback.from_user.id)

    if not bookmarks:
        await callback.answer(
            "نشانکی برای حذف وجود ندارد.",
            show_alert=True
        )
        return

    bookmarks.clear()

    await callback.answer("تمام نشانک‌ها حذف شدند.")

    if callback.message:
        await callback.message.edit_text(
            "🗑 <b>تمام نشانک‌ها حذف شدند.</b>"
        )
