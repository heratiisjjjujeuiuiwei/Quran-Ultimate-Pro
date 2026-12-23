
from aiogram import Router
from aiogram.types import CallbackQuery

router = Router()


@router.callback_query()
async def menu_handler(callback: CallbackQuery):

    await callback.answer(
        "⚠️ این درخواست شناخته نشد یا هنوز فعال نشده است.\n"
        "لطفاً از منوی اصلی استفاده کنید.",
        show_alert=True
    )
