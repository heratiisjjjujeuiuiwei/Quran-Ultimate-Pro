
import logging

import aiohttp

from aiogram import Router, F
from aiogram.types import CallbackQuery, BufferedInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.audio import get_surah_audio_url
from app.keyboards.quran import SURAH_NAMES


router = Router()
logger = logging.getLogger(__name__)

SURAHS_PER_PAGE = 10
MAX_AUDIO_SIZE = 49 * 1024 * 1024

AUDIO_TIMEOUT = aiohttp.ClientTimeout(
    total=90,
    connect=15
)


def audio_keyboard(page: int = 0):
    builder = InlineKeyboardBuilder()

    start = page * SURAHS_PER_PAGE
    end = min(start + SURAHS_PER_PAGE, 114)

    for number in range(start + 1, end + 1):
        name = SURAH_NAMES[number - 1]

        builder.button(
            text=f"{number}. {name}",
            callback_data=f"audio_surah:{number}"
        )

    if page > 0:
        builder.button(
            text="⬅️ صفحه قبل",
            callback_data=f"audio_list:{page - 1}"
        )

    if end < 114:
        builder.button(
            text="صفحه بعد ➡️",
            callback_data=f"audio_list:{page + 1}"
        )

    builder.adjust(2)
    return builder.as_markup()


@router.callback_query(F.data == "quran_audio")
async def open_audio_menu(callback: CallbackQuery):

    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "🎧 <b>تلاوت قرآن کریم</b>\n\n"
            "👤 قاری: مشاری راشد العفاسی\n"
            "📖 روایت: حفص عن عاصم\n"
            "🎵 فرمت: MP3\n\n"
            "سوره موردنظر را انتخاب کنید:",
            reply_markup=audio_keyboard(0)
        )


@router.callback_query(F.data.startswith("audio_list:"))
async def change_audio_page(callback: CallbackQuery):

    try:
        page = int(callback.data.split(":")[1])

        if not 0 <= page <= 11:
            raise ValueError

        await callback.answer()

        if callback.message:
            await callback.message.edit_reply_markup(
                reply_markup=audio_keyboard(page)
            )

    except (ValueError, IndexError):
        await callback.answer(
            "صفحه نامعتبر است.",
            show_alert=True
        )


@router.callback_query(F.data.startswith("audio_surah:"))
async def play_surah_audio(callback: CallbackQuery):

    try:
        surah = int(callback.data.split(":")[1])

        if not 1 <= surah <= 114:
            raise ValueError

    except (ValueError, IndexError):
        await callback.answer(
            "شماره سوره نامعتبر است.",
            show_alert=True
        )
        return

    await callback.answer("🎧 در حال دریافت فایل صوتی...")

    if not callback.message:
        return

    name = SURAH_NAMES[surah - 1]
    audio_url = get_surah_audio_url(surah)

    try:
        async with aiohttp.ClientSession(
            timeout=AUDIO_TIMEOUT
        ) as session:

            async with session.get(audio_url) as response:
                response.raise_for_status()

                audio_data = bytearray()

                async for chunk in response.content.iter_chunked(1024 * 1024):
                    audio_data.extend(chunk)

                    if len(audio_data) > MAX_AUDIO_SIZE:
                        raise ValueError(
                            "Audio file exceeds upload size limit"
                        )

                if not audio_data:
                    raise ValueError("Downloaded audio is empty")

        audio_file = BufferedInputFile(
            bytes(audio_data),
            filename=f"surah_{surah:03d}.mp3"
        )

        await callback.message.answer_audio(
            audio=audio_file,
            title=f"تلاوت سوره {name}",
            performer="مشاری راشد العفاسی",
            caption=(
                f"🎧 <b>تلاوت سوره {name}</b>\n\n"
                "قاری: مشاری راشد العفاسی\n"
                "روایت: حفص عن عاصم"
            )
        )

    except Exception:
        logger.exception(
            "Audio download or upload failed for surah %s",
            surah
        )

        await callback.message.answer(
            f"⚠️ ارسال فایل صوتی سوره {name} موفق نشد.\n\n"
            "می‌توانید از لینک مستقیم زیر استفاده کنید:\n"
            f"{audio_url}"
        )
