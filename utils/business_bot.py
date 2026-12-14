import logging
import os
from pathlib import Path

import dotenv
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.token import TokenValidationError

from handlers.autoanswer import autoanswer_router
from handlers.errors_router import errors_router
from handlers.setting_autoanswer import setting_answer_router
from middlewares.antispam_middleware import AntispamMiddleware
from utils.autoanswer import Autoanswer
from utils.database import Database

logger = logging.getLogger(__name__)

class BusinessBot:
    def __init__(self, base_dir: Path) -> None:

        dotenv.load_dotenv()

        self.token: str | None = os.getenv("TOKEN")
        self.base_dir = base_dir

        self.bot: Bot | None = None
        self.dp: Dispatcher | None = None
        self.database: Database | None = None
        self.autoanswer: Autoanswer | None = None

    async def run(self) -> None:
        if self.token is None:
            raise RuntimeError("TOKEN is not founded in .env")

        try:
            self.bot = Bot(self.token)
        except TokenValidationError:
            raise RuntimeError("TOKEN is invalid")


        self.database = Database(self.base_dir)
        await self.database.connect()

        self.autoanswer = Autoanswer()


        self.dp = Dispatcher(storage=MemoryStorage())

        self.dp["bot"] = self.bot
        self.dp["database"] = self.database
        self.dp["autoanswer"] = self.autoanswer

        self.dp.update.middleware.register(AntispamMiddleware())


        self.dp.include_router(errors_router)
        self.dp.include_router(setting_answer_router)
        self.dp.include_router(autoanswer_router)

        await self.bot.delete_webhook(drop_pending_updates=True)

        try:
            await self.dp.start_polling(self.bot)
        finally:
            await self.destroy()

    async def destroy(self) -> None:
        if self.database:
            await self.database.close()
            self.database = None
