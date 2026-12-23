from aiogram import Router
from aiogram.types import CallbackQuery

router = Router()


@router.callback_query()
async def menu_handler(callback: CallbackQuery):

    await callback.answer(
        "این گزینه هنوز پشتیبانی نمی‌شود.",
        show_alert=True
    )
