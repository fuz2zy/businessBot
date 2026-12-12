from aiogram.types import BusinessConnection, Message
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram import Router, Bot, F


from utils.database import Database
from utils.autoanswer import Autoanswer

import logging


business_router = Router()
logger = logging.getLogger(__name__)


@business_router.business_connection()
async def on_business_connection(connection: BusinessConnection, database: Database) -> None:
    if connection.is_enabled:
        await database.add_connection(connection.user.id, connection.id)

        logger.info(f"User {connection.user.username} id {connection.user.id} UPDATED the connection")
    else:
        await database.del_connection(connection.user.id)
        logger.info(f"User {connection.user.username} id {connection.user.id} DISCONNECTED")


@business_router.business_message()
async def on_business_message(message: Message, database: Database, autoanswer: Autoanswer, bot: Bot) -> None:
    if message.from_user is None:
        logger.warning(f"Handler on business_message but massage has no user, message.chat.id = {message.chat.id}")
        return

    connection_id = message.business_connection_id
    if connection_id is None:
        logger.warning(f"Handler on business_message but massage has no connection_id, message.from_user.id = {message.from_user.id}")
        return

    connection = await bot.get_business_connection(connection_id)
    owner_id = connection.user.id

    await database.add_connection(owner_id, connection_id)

    sender = message.from_user
    if sender is None:
        logger.warning(f"Sender from handler business_message is NONE, message.chat.id = {message.chat.id})")
        return

    sender_id = sender.id

    if sender.is_bot:
        logger.warning(f"Sender from handler business message is BOT, sender_id = {sender.id}")
        return

    owner = await database.get_user(owner_id)
    if owner is None:
        logger.warning(f"Owner from database is NONE in business_message handler, owner_id = {owner_id}")
        return

    if autoanswer.can_send_answer(owner, sender_id):
        try:
            await bot.delete_business_messages(connection_id, autoanswer.get_messages(owner, sender_id))
        except TelegramBadRequest as e:
            logger.warning(f"Cant delete messages in chat_id = {message.chat.id}, exception = {e}")

        conetnt = list(map(bool, str(owner["allowed_answer_content"])))
        allowed_answer_content: dict[str, bool] = {
            "text": conetnt[0],
            "image": conetnt[1],
            "audio": conetnt[2],
            "sticker": conetnt[3],
        }
        messages = []

        if allowed_answer_content["sticker"] is not None and owner["answer_sticker_id"] is not None:
            sticker_message = await bot.send_sticker(sender_id, owner["answer_sticker_id"], business_connection_id=connection_id)
            messages.append(sticker_message.message_id)

        if allowed_answer_content["image"] is not None and owner["answer_image_id"] is not None:
            if allowed_answer_content["text"] is not None and owner["answer_text"] is not None:
                photo_message = await bot.send_photo(sender_id, owner["answer_image_id"], caption=owner["answer_text"], business_connection_id=connection_id)
            else:
                photo_message = await bot.send_photo(sender_id, owner["answer_image_id"], business_connection_id=connection_id)
            messages.append(photo_message.message_id)

        elif allowed_answer_content["text"] is not None and owner["answer_text"] is not None:
            text_message = await bot.send_message(sender_id, owner["answer_text"], business_connection_id=connection_id)
            messages.append(text_message.message_id)

        if allowed_answer_content["audio"] is not None and owner["answer_audio_id"] is not None:
            audio_message = await bot.send_audio(sender_id, owner["answer_audio_id"], business_connection_id=connection_id)
            messages.append(audio_message.message_id)

        if messages == []:
            return

        autoanswer.register_autonswer(owner, sender_id, messages)



@business_router.message()
async def on_message(message: Message):
    logger.info(f"TEXT {message.text}")
