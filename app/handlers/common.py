from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext


router = Router()


@router.message(Command("cancel"))
async def cancel_operation(
    message: Message,
    state: FSMContext
):
    current_state = await state.get_state()

    if current_state is None:
        await message.answer(
            "ℹ️ عملیات فعالی برای لغو وجود ندارد."
        )
        return

    await state.clear()

    await message.answer(
        "✅ عملیات با موفقیت لغو شد.\n\n"
        "برای شروع دوباره از منوی اصلی استفاده کنید."
    )
