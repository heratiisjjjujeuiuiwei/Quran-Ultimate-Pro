
from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from app.storage import storage
from app.keyboards.main_menu import main_menu

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message):
    user = storage.get_user(message.from_user.id)
    user["joined_at"] = message.date.isoformat()

    await message.answer(
        "🕌 <b>به قرآن Ultimate Pro خوش آمدید!</b>\n\n"
        "قرآن کریم، ترجمه، تفسیر و امکانات مطالعه "
        "در این ربات در دسترس شما قرار می‌گیرد.\n\n"
        "یکی از گزینه‌های زیر را انتخاب کنید:",
        reply_markup=main_menu(),
    )
