import logging

from aiogram import Bot, Router
from aiogram.types import BusinessConnection, Message, business_connection

from utils import models
from utils.autoanswer import Autoanswer
from utils.database import Database

autoanswer_router = Router()
logger = logging.getLogger(__name__)


@autoanswer_router.business_connection()
async def on_business_connection(connection: BusinessConnection, database: Database) -> None:
    if connection.is_enabled:
        await database.add_connection(connection.user.id, connection.id)

        logger.info(f"User {connection.user.username} id {connection.user.id} UPDATED the connection")
    else:
        await database.del_connection(connection.user.id)
        logger.info(f"User {connection.user.username} id {connection.user.id} DISCONNECTED")



@autoanswer_router.business_message()
async def on_business_message(message: Message, database: Database, autoanswer: Autoanswer, bot: Bot) -> None:
    if message.from_user is None:
        logger.warning(f"Handler on business_message but massage has no user, message.chat.id = {message.chat.id}")
        return

    connection_id = message.business_connection_id
    if connection_id is None:
        logger.warning(f"Handler on business_message but massage has no connection_id, message.from_user.id = {message.from_user.id}")
        return

    connection = await bot.get_business_connection(connection_id)
    owner_id: int = connection.user.id

    await database.add_connection(owner_id, connection_id)

    sender = message.from_user
    if sender is None:
        logger.warning(f"Sender from handler business_message is NONE, message.chat.id = {message.chat.id})")
        return

    sender_id = sender.id

    if sender.is_bot:
        logger.warning(f"Sender from handler business message is BOT, sender_id = {sender.id}")
        return

    owner: models.User = await database.get_user(owner_id)

    print(autoanswer.data)

    if owner.user_id == sender_id:
        await bot.delete_business_messages(connection_id, autoanswer.get_messages(owner, message.chat.id))


    if autoanswer.can_send_answer(owner, sender_id):

        await bot.delete_business_messages(connection_id, autoanswer.get_messages(owner, sender_id))


        only_allowed_content: models.AnswerContent = owner.answer_content.only_allowed(owner.allowed_answer_content)

        messages = []

        if only_allowed_content.sticker is not None:
            sticker_message = await bot.send_sticker(sender_id, only_allowed_content.sticker, business_connection_id=connection_id)
            messages.append(sticker_message.message_id)

        if only_allowed_content.image is not None:
            if only_allowed_content.text is not None:
                photo_message = await bot.send_photo(sender_id, only_allowed_content.image, caption=only_allowed_content.text + "\n\n<i><u>Autoanswer via @fuzzyteestbot</u></i>", parse_mode="html", business_connection_id=connection_id)
            else:
                photo_message = await bot.send_photo(sender_id, only_allowed_content.image, business_connection_id=connection_id)
            messages.append(photo_message.message_id)

        elif only_allowed_content.text is not None:
            text_message = await bot.send_message(sender_id, only_allowed_content.text + "\n\n<i><u>Autoanswer via @fuzzyteestbot</u></i>", parse_mode="html", business_connection_id=connection_id)
            messages.append(text_message.message_id)

        if only_allowed_content.audio is not None:
            audio_message = await bot.send_audio(sender_id, only_allowed_content.audio, business_connection_id=connection_id)
            messages.append(audio_message.message_id)

        if messages == []:
            return

        autoanswer.register_autonswer(owner, sender_id, messages)
