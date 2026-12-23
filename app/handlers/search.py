
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from app.search import search_ayahs
from app.keyboards.quran import SURAH_NAMES


router = Router()

MAX_RESULTS = 10


class SearchStates(StatesGroup):
    waiting_for_query = State()


# Start Quran search
@router.callback_query(F.data == "quran_search")
async def start_search(
    callback: CallbackQuery,
    state: FSMContext
):

    await state.set_state(
        SearchStates.waiting_for_query
    )

    await callback.answer()

    if callback.message:
        await callback.message.answer(
            "🔎 <b>جستجوی قرآن کریم</b>\n\n"
            "عبارت موردنظر خود را به زبان عربی بفرستید.\n\n"
            "مثال:\n"
            "<code>الحمد لله</code>\n\n"
            "برای لغو عملیات دستور /cancel را بفرستید."
        )


# Process search query
@router.message(
    SearchStates.waiting_for_query,
    F.text
)
async def process_search(
    message: Message,
    state: FSMContext
):

    query = message.text.strip()

    # Validate query
    if len(query) < 2:
        await message.answer(
            "⚠️ عبارت جستجو باید حداقل دو حرف داشته باشد.\n"
            "لطفاً دوباره تلاش کنید."
        )
        return

    if len(query) > 100:
        await message.answer(
            "⚠️ عبارت جستجو بیش از حد طولانی است.\n"
            "لطفاً عبارت کوتاه‌تری بفرستید."
        )
        return

    # Search Quran
    try:
        results = search_ayahs(
            query,
            limit=MAX_RESULTS
        )

    except Exception:
        await message.answer(
            "❌ هنگام جستجو مشکلی رخ داد.\n"
            "لطفاً دوباره تلاش کنید."
        )
        return

    if not results:
        await message.answer(
            "❌ نتیجه‌ای پیدا نشد.\n\n"
            "می‌توانید عبارت دیگری بفرستید.\n"
            "برای لغو جستجو: /cancel"
        )
        return

    # Search completed
    await state.clear()

    response = (
        "🔎 <b>نتایج جستجو در قرآن کریم</b>\n\n"
    )

    for index, ayah in enumerate(results, start=1):

        surah_name = SURAH_NAMES[ayah.surah - 1]

        response += (
            f"<b>{index}. 📖 سوره {surah_name}</b>\n"
            f"شماره سوره: {ayah.surah}\n"
            f"شماره آیه: {ayah.number}\n\n"
            f"{ayah.text}\n\n"
            "━━━━━━━━━━━━━━\n\n"
        )

    response += (
        f"🔢 تعداد نتایج: {len(results)}\n"
        f"🔍 عبارت جستجو: {query}"
    )

    # Telegram message length protection
    if len(response) <= 4000:
        await message.answer(response)
    else:
        await message.answer(
            "⚠️ نتایج جستجو طولانی هستند."
        )


# Handle non-text messages during search
@router.message(SearchStates.waiting_for_query)
async def reject_non_text_search(message: Message):

    await message.answer(
        "لطفاً عبارت جستجو را به صورت متن ارسال کنید."
    )
