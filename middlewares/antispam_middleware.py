import time
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject


class AntispamMiddleware(BaseMiddleware):

    def __init__(self):
        self.cooldown: float = 1
        self.users_last_action: dict[int, float]= {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any]
    ) -> Any:

        user = data["event_from_user"]
        if user is None:
            return await handler(event, data)

        user_id = user.id
        if user.id not in self.users_last_action:
            self.users_last_action[user_id] = 0.0

        if time.time() - self.users_last_action[user_id] >= self.cooldown:
            self.users_last_action[user_id] = time.time()
            return await handler(event, data)

        return
