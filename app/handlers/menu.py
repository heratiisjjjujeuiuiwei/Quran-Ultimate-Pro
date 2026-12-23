
from aiogram import Router
from aiogram.types import CallbackQuery

router = Router()


@router.callback_query()
async def menu_handler(callback: CallbackQuery):
    messages = {
        "quran_read": "📖 بخش مطالعه قرآن در حال آماده‌سازی است.",
        "quran_search": "🔎 بخش جستجوی آیات در حال آماده‌سازی است.",
        "translation_fa": "🌍 ترجمه فارسی در حال آماده‌سازی است.",
        "translation_ps": "🌍 ترجمه دری در حال آماده‌سازی است.",
        "quran_audio": "🎧 بخش تلاوت صوتی در حال آماده‌سازی است.",
        "quran_tafsir": "📚 بخش تفسیر در حال آماده‌سازی است.",
        "daily_ayah": "✨ بخش آیه روز در حال آماده‌سازی است.",
        "bookmarks": "🔖 بخش نشانک‌ها در حال آماده‌سازی است.",
        "reading_progress": "📊 بخش پیشرفت مطالعه در حال آماده‌سازی است.",
    }

    message = messages.get(
        callback.data,
        "این گزینه شناخته نشد."
    )

    await callback.answer()

    if callback.message:
        await callback.message.answer(message)
