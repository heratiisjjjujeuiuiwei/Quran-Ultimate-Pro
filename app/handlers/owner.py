
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.config import load_config
from app.storage import storage


router = Router()


def is_owner(user_id: int) -> bool:
    config = load_config()
    return user_id == config.owner_id


def get_owner_stats() -> str:

    total_users = len(storage.users)

    total_bookmarks = sum(
        len(items)
        for items in storage.bookmarks.values()
    )

    users_with_progress = len(storage.progress)

    users_with_bookmarks = sum(
        1
        for items in storage.bookmarks.values()
        if items
    )

    return (
        "🔐 <b>پنل اختصاصی مالک</b>\n\n"
        "📊 <b>آمار ربات</b>\n\n"
        f"👥 کل کاربران ثبت‌شده: {total_users}\n"
        f"⭐ کل نشانک‌ها: {total_bookmarks}\n"
        f"👤 کاربران دارای نشانک: {users_with_bookmarks}\n"
        f"📖 کاربران دارای پیشرفت مطالعه: {users_with_progress}\n\n"
        "🟢 وضعیت: ربات در حال پاسخ‌گویی\n\n"
        "🛡 دسترسی مالک تأیید شد.\n"
        "━━━━━━━━━━━━━━\n"
        "ℹ️ اطلاعات آماری در حافظه موقت نگهداری می‌شوند."
    )


def owner_keyboard():
    builder = InlineKeyboardBuilder()

    builder.button(
        text="🔄 به‌روزرسانی آمار",
        callback_data="owner_refresh"
    )

    return builder.as_markup()


@router.message(Command("owner"))
async def owner_panel(message: Message):

    if not message.from_user or not is_owner(
        message.from_user.id
    ):
        await message.answer(
            "⛔ شما اجازه دسترسی به پنل مالک را ندارید."
        )
        return

    await message.answer(
        get_owner_stats(),
        reply_markup=owner_keyboard()
    )


@router.callback_query(F.data == "owner_refresh")
async def refresh_owner_panel(callback: CallbackQuery):

    if not is_owner(callback.from_user.id):
        await callback.answer(
            "⛔ دسترسی غیرمجاز است.",
            show_alert=True
        )
        return

    await callback.answer(
        "آمار به‌روزرسانی شد."
    )

    if callback.message:
        await callback.message.edit_text(
            get_owner_stats(),
            reply_markup=owner_keyboard()
        )
