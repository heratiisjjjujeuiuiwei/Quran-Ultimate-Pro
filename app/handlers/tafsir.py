import html

from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.tafsir import get_ayah_tafsir
from app.quran import quran
from app.keyboards.quran import SURAH_NAMES


router = Router()

SURAHS_PER_PAGE = 10


class TafsirStates(StatesGroup):
    waiting_for_ayah = State()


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


@router.callback_query(F.data == "quran_tafsir")
async def open_tafsir(callback: CallbackQuery):

    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "📚 <b>تفسیر قرآن کریم</b>\n\n"
            "منبع: تفسیر عربی المیسر\n\n"
            "لطفاً سوره موردنظر را انتخاب کنید:",
            reply_markup=tafsir_keyboard()
        )


@router.callback_query(F.data.startswith("taf_list:"))
async def change_tafsir_page(callback: CallbackQuery):

    await callback.answer()

    page = int(callback.data.split(":")[1])

    if not 0 <= page <= 11:
        return

    if callback.message:
        await callback.message.edit_reply_markup(
            reply_markup=tafsir_keyboard(page)
        )


@router.callback_query(F.data.startswith("taf_surah:"))
async def select_tafsir_surah(
    callback: CallbackQuery,
    state: FSMContext
):

    await callback.answer()

    surah = int(callback.data.split(":")[1])

    if not 1 <= surah <= 114:
        return

    await state.update_data(surah=surah)
    await state.set_state(TafsirStates.waiting_for_ayah)

    if callback.message:
        await callback.message.answer(
            f"📖 سوره <b>{SURAH_NAMES[surah - 1]}</b> انتخاب شد.\n\n"
            f"تعداد آیات این سوره: {quran.total_ayahs(surah)}\n\n"
            "شماره آیه موردنظر را ارسال کنید:"
        )


@router.message(TafsirStates.waiting_for_ayah, F.text)
async def show_tafsir(
    message: Message,
    state: FSMContext
):

    if not message.text.strip().isdigit():
        await message.answer(
            "❌ لطفاً فقط شماره آیه را به عدد ارسال کنید."
        )
        return

    ayah = int(message.text.strip())

    data = await state.get_data()
    surah = data.get("surah")

    if not surah:
        await state.clear()
        await message.answer(
            "اطلاعات انتخاب سوره پیدا نشد. دوباره تلاش کنید."
        )
        return

    if not 1 <= ayah <= quran.total_ayahs(surah):
        await message.answer(
            f"شماره آیه باید بین ۱ تا "
            f"{quran.total_ayahs(surah)} باشد."
        )
        return

    try:
        result = await get_ayah_tafsir(surah, ayah)

        arabic_text = html.escape(
            result.get("arabic_text", "")
        )

        tafsir_text = html.escape(
            result.get("translation", "")
        )

        footnotes = html.escape(
            result.get("footnotes", "")
        )

        response = (
            "📚 <b>تفسیر قرآن کریم</b>\n\n"
            f"سوره: {SURAH_NAMES[surah - 1]}\n"
            f"آیه: {ayah}\n\n"
            f"📖 <b>متن آیه:</b>\n"
            f"{arabic_text}\n\n"
            f"📝 <b>تفسیر المیسر:</b>\n"
            f"{tafsir_text}"
        )

        if footnotes:
            response += (
                f"\n\n📌 <b>توضیحات:</b>\n"
                f"{footnotes}"
            )

        response += "\n\nمنبع: QuranEnc.com"

        await message.answer(response)

        await state.clear()

    except Exception:
        await message.answer(
            "❌ دریافت تفسیر با مشکل روبه‌رو شد. "
            "لطفاً بعداً تلاش کنید."
        )
