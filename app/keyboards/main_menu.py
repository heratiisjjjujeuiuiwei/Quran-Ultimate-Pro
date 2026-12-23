
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📖 مطالعه قرآن",
                    callback_data="quran_read"
                ),
                InlineKeyboardButton(
                    text="🔎 جستجوی آیات",
                    callback_data="quran_search"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🌍 ترجمه فارسی",
                    callback_data="translation_fa"
                ),
                InlineKeyboardButton(
                    text="🌍 ترجمه دری",
                    callback_data="translation_ps"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🎧 تلاوت صوتی",
                    callback_data="quran_audio"
                ),
                InlineKeyboardButton(
                    text="📚 تفسیر قرآن",
                    callback_data="quran_tafsir"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="✨ آیه روز",
                    callback_data="daily_ayah"
                ),
                InlineKeyboardButton(
                    text="🔖 نشانک‌ها",
                    callback_data="bookmarks"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="📊 پیشرفت مطالعه",
                    callback_data="reading_progress"
                ),
            ],
        ]
    )
