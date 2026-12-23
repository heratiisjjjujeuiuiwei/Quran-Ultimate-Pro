from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.config import load_config
from app.storage import storage


router = Router()


@router.message(Command("owner"))
async def owner_panel(message: Message):

    config = load_config()

    if message.from_user.id != config.owner_id:
        await message.answer(
            "⛔ شما اجازه دسترسی به پنل مالک را ندارید."
        )
        return

    total_users = len(storage.users)
    total_bookmarks = sum(
        len(items) for items in storage.bookmarks.values()
    )
    users_with_progress = len(storage.progress)

    response = (
        "🔐 <b>پنل اختصاصی مالک</b>\n\n"
        "📊 <b>آمار ربات</b>\n\n"
        f"👥 کاربران فعال: {total_users}\n"
        f"⭐ نشانک‌های ثبت‌شده: {total_bookmarks}\n"
        f"📖 کاربران دارای پیشرفت مطالعه: {users_with_progress}\n\n"
        "🛡 دسترسی شما تأیید شد."
    )

    await message.answer(response)
