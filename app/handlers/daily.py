
import html
import logging

from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.tafsir import get_ayah_tafsir
from app.quran import quran
from app.keyboards.quran import SURAH_NAMES


router = Router()

logger = logging.getLogger(__name__)

SURAHS_PER_PAGE = 10


class TafsirStates(StatesGroup):
    waiting_for_ayah = State()


# Surah selection keyboard
def tafsir_keyboard(page: int = 0):

    builder = InlineKeyboardBuilder()

    start = page * SURAHS_PER_PAGE
    end = min(start + SURAHS_PER_PAGE, 114)

    for number in range(start + 1, end + 1):

        builder.button(
            text=f"{number}. {SURAH_NAMES[number - 1]}",
            callback_data=f"taf_surah:{number}"
        )

    if page > 0:
        builder.button(
            text="⬅️ صفحه قبل",
            callback_data=f"taf_list:{page - 1}"
        )

    if end < 114:
        builder.button(
            text="صفحه بعد ➡️",
            callback_data=f"taf_list:{page + 1}"
        )

    builder.adjust(2)

    return builder.as_markup()


# Open tafsir menu
@router.callback_query(F.data == "quran_tafsir")
async def open_tafsir(callback: CallbackQuery):

    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "📚 <b>تفسیر قرآن کریم</b>\n\n"
            "📖 منبع: تفسیر المیسر\n"
            "🌐 زبان تفسیر: عربی\n\n"
            "لطفاً سوره موردنظر را انتخاب کنید:",
            reply_markup=tafsir_keyboard(0)
        )


# Change surah list page
@router.callback_query(F.data.startswith("taf_list:"))
async def change_tafsir_page(callback: CallbackQuery):

    try:
        page = int(callback.data.split(":")[1])

        if not 0 <= page <= 11:
            raise ValueError

        await callback.answer()

        if callback.message:
            await callback.message.edit_reply_markup(
                reply_markup=tafsir_keyboard(page)
            )

    except (ValueError, IndexError):
        await callback.answer(
            "صفحه نامعتبر است.",
            show_alert=True
        )


# Select surah
@router.callback_query(F.data.startswith("taf_surah:"))
async def select_tafsir_surah(
    callback: CallbackQuery,
    state: FSMContext
):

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

    await callback.answer()

    await state.clear()

    await state.update_data(
        surah=surah
    )

    await state.set_state(
        TafsirStates.waiting_for_ayah
    )

    if callback.message:
        await callback.message.answer(
            f"📖 سوره <b>{SURAH_NAMES[surah - 1]}</b> انتخاب شد.\n\n"
            f"🔢 تعداد آیات: {quran.total_ayahs(surah)}\n\n"
            "شماره آیه موردنظر را ارسال کنید.\n\n"
            "برای لغو: /cancel"
        )


# Get tafsir for selected ayah
@router.message(
    TafsirStates.waiting_for_ayah,
    F.text
)
async def show_tafsir(
    message: Message,
    state: FSMContext
):

    raw_text = message.text.strip()

    if not raw_text.isdigit():

        await message.answer(
            "❌ لطفاً شماره آیه را فقط با عدد ارسال کنید."
        )
        return

    ayah_number = int(raw_text)

    data = await state.get_data()

    surah = data.get("surah")

    if surah is None:

        await state.clear()

        await message.answer(
            "❌ اطلاعات سوره پیدا نشد.\n"
            "لطفاً دوباره از منوی تفسیر شروع کنید."
        )
        return

    total = quran.total_ayahs(surah)

    if not 1 <= ayah_number <= total:

        await message.answer(
            f"⚠️ شماره آیه باید بین ۱ تا {total} باشد."
        )
        return

    try:

        result = await get_ayah_tafsir(
            surah,
            ayah_number
        )

        arabic_text = html.escape(
            str(result.get("arabic_text") or "")
        )

        tafsir_text = html.escape(
            str(result.get("translation") or "")
        )

        footnotes = html.escape(
            str(result.get("footnotes") or "")
        )

        if not tafsir_text:
            await message.answer(
                "❌ متن تفسیر برای این آیه در دسترس نیست."
            )
            return

        response = (
            "📚 <b>تفسیر قرآن کریم</b>\n\n"
            f"📖 سوره: {SURAH_NAMES[surah - 1]}\n"
            f"🔢 آیه: {ayah_number}\n\n"
        )

        if arabic_text:
            response += (
                "📜 <b>متن آیه:</b>\n"
                f"{arabic_text}\n\n"
            )

        response += (
            "📝 <b>تفسیر المیسر (عربی):</b>\n"
            f"{tafsir_text}"
        )

        if footnotes:
            response += (
                "\n\n📌 <b>توضیحات:</b>\n"
                f"{footnotes}"
            )

        response += (
            "\n\n🌐 منبع: QuranEnc"
        )

        # Telegram text limit protection
        if len(response) > 4000:
            response = response[:3900] + "\n\n..."

        await message.answer(response)

        await state.clear()

    except Exception:
        logger.exception(
            "Failed to fetch tafsir for surah %s ayah %s",
            surah,
            ayah_number
        )

        await message.answer(
            "❌ دریافت تفسیر با مشکل روبه‌رو شد.\n"
            "لطفاً بعداً دوباره تلاش کنید."
        )


# Reject non-text messages
@router.message(TafsirStates.waiting_for_ayah)
async def reject_non_text(message: Message):

    await message.answer(
        "لطفاً شماره آیه را به صورت متن ارسال کنید."
    )
