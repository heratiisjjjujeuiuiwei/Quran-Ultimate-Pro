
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


def tafsir_keyboard(page: int = 0):
    builder = InlineKeyboardBuilder()

    start = page * SURAHS_PER_PAGE
    end = min(start + SURAHS_PER_PAGE, 114)

    for number in range(start + 1, end + 1):
        name = SURAH_NAMES[number - 1]

        builder.button(
            text=f"{number}. {name}",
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
async def open_tafsir_menu(
    callback: CallbackQuery,
    state: FSMContext
):
    await state.clear()
    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "📝 <b>تفسیر مختصر قرآن کریم (فارسی)</b>\n\n"
            "لطفاً سوره موردنظر خود را انتخاب کن:",
            reply_markup=tafsir_keyboard(0)
        )


@router.callback_query(F.data.startswith("taf_list:"))
async def change_tafsir_page(callback: CallbackQuery):

    try:
        page = int(callback.data.split(":")[1])

        if not 0 <= page <= 11:
            raise ValueError

    except (ValueError, IndexError):
        await callback.answer(
            "صفحه نامعتبر است.",
            show_alert=True
        )
        return

    await callback.answer()

    if callback.message:
        await callback.message.edit_reply_markup(
            reply_markup=tafsir_keyboard(page)
        )


@router.callback_query(F.data.startswith("taf_surah:"))
async def select_tafsir_surah(
    callback: CallbackQuery,
    state: FSMContext
):

    try:
        surah = int(callback.data.split(":")[1])

        if not 1 <= surah <= 114:
            raise ValueError

        total_ayahs = quran.total_ayahs(surah)

    except (ValueError, IndexError):
        await callback.answer(
            "شماره سوره نامعتبر است.",
            show_alert=True
        )
        return

    await state.clear()
    await state.update_data(
        surah=surah,
        total_ayahs=total_ayahs
    )
    await state.set_state(TafsirStates.waiting_for_ayah)

    await callback.answer()

    if callback.message:
        surah_name = SURAH_NAMES[surah - 1]

        await callback.message.answer(
            f"📖 سوره <b>{html.escape(surah_name)}</b> انتخاب شد.\n\n"
            f"🔢 این سوره <b>{total_ayahs}</b> آیه دارد.\n\n"
            f"لطفاً شماره آیه را از <b>۱ تا {total_ayahs}</b> ارسال کن.\n\n"
            "مثال: <code>1</code>\n\n"
            "برای لغو درخواست: /cancel"
        )


@router.message(TafsirStates.waiting_for_ayah, F.text)
async def receive_tafsir_ayah(
    message: Message,
    state: FSMContext
):

    text = message.text.strip()

    if text.lower() == "/cancel":
        await state.clear()

        await message.answer(
            "❌ درخواست تفسیر لغو شد."
        )
        return

    if not text.isdigit():
        await message.answer(
            "⚠️ لطفاً فقط شماره آیه را به‌صورت عدد ارسال کن."
        )
        return

    ayah_number = int(text)

    data = await state.get_data()

    surah = data.get("surah")
    total_ayahs = data.get("total_ayahs")

    if surah is None or total_ayahs is None:
        await state.clear()

        await message.answer(
            "⚠️ اطلاعات سوره پیدا نشد. دوباره وارد بخش تفسیر شو."
        )
        return

    if not 1 <= ayah_number <= total_ayahs:
        await message.answer(
            f"⚠️ شماره آیه نامعتبر است.\n\n"
            f"این سوره فقط {total_ayahs} آیه دارد.\n"
            f"لطفاً عددی بین ۱ تا {total_ayahs} ارسال کن."
        )
        return

    try:
        ayah = quran.get_ayah(surah, ayah_number)

    except ValueError:
        await message.answer(
            "⚠️ آیه موردنظر پیدا نشد."
        )
        return

    await message.answer(
        "⏳ در حال دریافت تفسیر فارسی..."
    )

    try:
        result = await get_ayah_tafsir(surah, ayah_number)

        surah_name = SURAH_NAMES[surah - 1]

        arabic_text = html.escape(
            str(result.get("arabic_text") or ayah.text)
        )

        tafsir_text = html.escape(
            str(result.get("translation") or "")
        )

        footnotes = html.escape(
            str(result.get("footnotes") or "")
        )

        if not tafsir_text:
            raise ValueError("متن تفسیر خالی است.")

        response = (
            "📝 <b>تفسیر مختصر قرآن کریم (فارسی)</b>\n\n"
            f"📖 سوره: <b>{html.escape(surah_name)}</b>\n"
            f"🔢 آیه: <b>{ayah_number}</b>\n\n"
            f"🕋 <b>متن آیه:</b>\n"
            f"{arabic_text}\n\n"
            f"📚 <b>تفسیر:</b>\n"
            f"{tafsir_text}"
        )

        if footnotes:
            response += (
                "\n\n📌 <b>پاورقی:</b>\n"
                f"{footnotes}"
            )

        if len(response) > 4000:
            response = response[:3900] + "\n\n..."

        await message.answer(response)

        await state.clear()

    except Exception:
        logger.exception(
            "Failed to get Persian tafsir for %s:%s",
            surah,
            ayah_number
        )

        await message.answer(
            "⚠️ دریافت تفسیر با مشکل مواجه شد.\n"
            "لطفاً کمی بعد دوباره تلاش کن."
        )


@router.message(TafsirStates.waiting_for_ayah)
async def reject_non_text_tafsir(message: Message):

    await message.answer(
        "لطفاً شماره آیه را به‌صورت عدد ارسال کن.\n"
        "برای لغو درخواست، /cancel را بفرست."
    )
