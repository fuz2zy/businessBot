from aiogram.types import ErrorEvent
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import ExceptionTypeFilter
from aiogram import Router

import logging

logger = logging.getLogger(__name__)
errors_router = Router()


@errors_router.errors(ExceptionTypeFilter(TelegramBadRequest))
async def on_bad_request(err: ErrorEvent) -> bool:
    exception = err.exception

    if isinstance(exception, TelegramBadRequest):
        logger.warning(f"TelegramBadRequest: {exception.message}")
        return True
    return False

    