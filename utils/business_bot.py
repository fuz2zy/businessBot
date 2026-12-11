from aiogram.utils.token import TokenValidationError
from aiogram import Bot, Dispatcher
from pathlib import Path

from utils.database import Database
from utils.autoanswer import Autoanswer

from handlers.errors_router import errors_router
from handlers.business import business_router

import os
import logging
import dotenv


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
        logger.info("Database created successfully")

        self.autoanswer = Autoanswer()
        logger.info("Autoanswer created successfully")

        self.dp = Dispatcher()

        self.dp["bot"] = self.bot
        self.dp["database"] = self.database
        self.dp["autoanswer"] = self.autoanswer

        self.dp.include_router(errors_router)
        self.dp.include_router(business_router)

        try:
            await self.dp.start_polling(self.bot)
        finally:
            await self.destroy()

    async def destroy(self) -> None:
        if self.database:
            await self.database.close()
            self.database = None
        