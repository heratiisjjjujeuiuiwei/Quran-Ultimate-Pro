
import time

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery


class RateLimitMiddleware(BaseMiddleware):

    def __init__(
        self,
        message_cooldown: float = 1.0,
        callback_cooldown: float = 0.4,
        cleanup_interval: float = 300.0,
    ):

        self.message_cooldown = message_cooldown
        self.callback_cooldown = callback_cooldown
        self.cleanup_interval = cleanup_interval

        self.message_requests: dict[int, float] = {}
        self.callback_requests: dict[int, float] = {}

        self.last_cleanup = time.monotonic()

    def cleanup(self, now: float):

        if now - self.last_cleanup < self.cleanup_interval:
            return

        expiration = now - max(
            self.cleanup_interval,
            60.0
        )

        self.message_requests = {
            user_id: timestamp
            for user_id, timestamp in self.message_requests.items()
            if timestamp >= expiration
        }

        self.callback_requests = {
            user_id: timestamp
            for user_id, timestamp in self.callback_requests.items()
            if timestamp >= expiration
        }

        self.last_cleanup = now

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

        self.cleanup(now)

        if isinstance(event, Message):

            requests = self.message_requests
            cooldown = self.message_cooldown

        elif isinstance(event, CallbackQuery):

            requests = self.callback_requests
            cooldown = self.callback_cooldown

        else:
            return await handler(event, data)

        last = requests.get(user.id, 0.0)

        if now - last < cooldown:

            if isinstance(event, CallbackQuery):
                try:
                    await event.answer(
                        "⏳ کمی صبر کنید و دوباره تلاش کنید."
                    )
                except Exception:
                    pass

            elif isinstance(event, Message):
                await event.answer(
                    "⏳ لطفاً کمی آهسته‌تر درخواست بفرستید."
                )

            return

        requests[user.id] = now

        return await handler(event, data)
