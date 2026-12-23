import time

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery


class RateLimitMiddleware(BaseMiddleware):

    def __init__(self, cooldown: float = 0.7):
        self.cooldown = cooldown
        self.last_request: dict[int, float] = {}

    async def __call__(
        self,
        handler,
        event,
        data
    ):

        user = getattr(event, "from_user", None)

        if user is None:
            return await handler(event, data)

        now = time.monotonic()
        last = self.last_request.get(user.id, 0)

        if now - last < self.cooldown:

            if isinstance(event, CallbackQuery):
                await event.answer(
                    "⏳ کمی صبر کنید و دوباره تلاش کنید."
                )

            elif isinstance(event, Message):
                await event.answer(
                    "⏳ لطفاً کمی آهسته‌تر درخواست بفرستید."
                )

            return

        self.last_request[user.id] = now

        return await handler(event, data)
