from aiogram.types import BusinessConnection, Message
from aiogram import Router, Bot, F

from utils.database import Database
from utils.autoanswer import Autoanswer

import logging


business_router = Router()
logger = logging.getLogger(__name__)

@business_router.business_connection()
async def on_business_connection(conn: BusinessConnection, database: Database) -> None:
    if conn.is_enabled:
        await database.add_connection(conn.id, conn.user.id)
        logger.info(f"User {conn.user.username} id {conn.user.id} UPDATED the connection")
    else:
        await database.del_connection(conn.id)
        logger.info(f"User {conn.user.username} id {conn.user.id} DISCONNECTED")


@business_router.message(F.business_connection_id.is_not(None))
async def on_business_message(message: Message, database: Database, autoanswer: Autoanswer, bot: Bot) -> None:
    conn_id = message.business_connection_id
    if conn_id is None:
        raise RuntimeError("Message has no business connection id")

    owner = await database.get_user(conn_id)
    if owner is None:
        return

    await database.add_connection(conn_id, owner["user_id"])

    other_user = message.from_user
    if other_user is None:
        return

    await autoanswer.send_autoanswer(owner, other_user, bot)
