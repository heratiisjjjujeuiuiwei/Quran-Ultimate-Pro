
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from app.search import search_ayahs
from app.keyboards.quran import SURAH_NAMES


router = Router()


class SearchStates(StatesGroup):
    waiting_for_query = State()


@router.callback_query(F.data == "quran_search")
async def start_search(
    callback: CallbackQuery,
    state: FSMContext
):
    await state.set_state(SearchStates.waiting_for_query)

    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "🔎 عبارت موردنظر خود را برای جستجو در قرآن بفرستید.\n\n"
            "مثال: الحمد لله"
        )


@router.message(SearchStates.waiting_for_query, F.text)
async def process_search(
    message: Message,
    state: FSMContext
):
    query = message.text.strip()

    if len(query) < 2:
        await message.answer(
            "لطفاً حداقل دو حرف وارد کنید."
        )
        return

    results = search_ayahs(query, limit=10)

    await state.clear()

    if not results:
        await message.answer(
            "❌ نتیجه‌ای برای عبارت موردنظر پیدا نشد."
        )
        return

    response = "🔎 <b>نتایج جستجو:</b>\n\n"

    for ayah in results:
        surah_name = SURAH_NAMES[ayah.surah - 1]

        response += (
            f"📖 <b>{surah_name}</b> "
            f"(سوره {ayah.surah}، آیه {ayah.number})\n"
            f"{ayah.text}\n\n"
        )

    response += f"تعداد نتایج نمایش‌داده‌شده: {len(results)}"

    await message.answer(response)
