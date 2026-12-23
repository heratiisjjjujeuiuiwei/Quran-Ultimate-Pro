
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

    valid_bookmarks = []

    for item in bookmarks:
        try:
            surah = int(item["surah"])
            ayah = int(item["ayah"])

            verse = quran.get_ayah(surah, ayah)

            valid_bookmarks.append({
                "surah": surah,
                "ayah": ayah
            })

        except (ValueError, KeyError, TypeError):
            continue

    if not valid_bookmarks:
        if callback.message:
            await callback.message.answer(
                "نشانک معتبری پیدا نشد."
            )
        return

    for index, item in enumerate(valid_bookmarks, start=1):

        surah = item["surah"]
        ayah = item["ayah"]

        surah_name = SURAH_NAMES[surah - 1]

        response += (
            f"{index}. 📖 {surah_name}\n"
            f"🔢 آیه {ayah}\n\n"
        )

        builder.button(
            text=f"📖 {surah_name} - {ayah}",
            callback_data=f"bookmark_open:{surah}:{ayah}"
        )

        builder.button(
            text=f"🗑 حذف {index}",
            callback_data=f"bookmark_delete:{surah}:{ayah}"
        )

    builder.button(
        text="🗑 حذف همه نشانک‌ها",
        callback_data="bookmark_delete_all"
    )

    builder.adjust(1)

    if callback.message:
        await callback.message.answer(
            response[:3500],
            reply_markup=builder.as_markup()
        )


@router.callback_query(F.data.startswith("bookmark_open:"))
async def open_bookmark(callback: CallbackQuery):

    try:
        _, surah_text, ayah_text = callback.data.split(":")

        surah = int(surah_text)
        ayah_number = int(ayah_text)

        ayah = quran.get_ayah(surah, ayah_number)

        if {"surah": surah, "ayah": ayah_number} not in storage.get_bookmarks(
            callback.from_user.id
        ):
            await callback.answer(
                "این آیه در نشانک‌های شما نیست.",
                show_alert=True
            )
            return

        surah_name = SURAH_NAMES[surah - 1]

        response = (
            "⭐ <b>آیه نشانک‌گذاری‌شده</b>\n\n"
            f"📖 سوره: {surah_name}\n"
            f"🔢 آیه: {ayah_number}\n\n"
            f"{ayah.text}"
        )

        await callback.answer()

        if callback.message:
            await callback.message.answer(response)

    except (ValueError, IndexError):
        await callback.answer(
            "❌ آیه موردنظر پیدا نشد.",
            show_alert=True
        )


@router.callback_query(F.data.startswith("bookmark_delete:"))
async def delete_bookmark(callback: CallbackQuery):

    try:
        _, surah_text, ayah_text = callback.data.split(":")

        surah = int(surah_text)
        ayah = int(ayah_text)

        bookmarks = storage.get_bookmarks(
            callback.from_user.id
        )

        item = {
            "surah": surah,
            "ayah": ayah
        }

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
                "✅ نشانک با موفقیت حذف شد.\n\n"
                "برای مشاهده نشانک‌های باقی‌مانده، دوباره گزینه نشانک‌ها را انتخاب کنید."
            )

    except (ValueError, IndexError):
        await callback.answer(
            "اطلاعات نشانک نامعتبر است.",
            show_alert=True
        )


@router.callback_query(F.data == "bookmark_delete_all")
async def delete_all_bookmarks(callback: CallbackQuery):

    user_id = callback.from_user.id

    bookmarks = storage.get_bookmarks(user_id)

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
            "🗑 <b>تمام نشانک‌ها حذف شدند.</b>\n\n"
            "فهرست نشانک‌های شما اکنون خالی است."
        )
