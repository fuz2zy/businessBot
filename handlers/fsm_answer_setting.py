from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery, InputRichMessage
from aiogram import Router, F, Bot

from utils.database import Database
from utils.autoanswer import Autoanswer
from utils.markup_builder import MarkupBuilder
from utils.text_builder import TextBuilder
from utils.callback_data import ChangeAutoanswerContentData, SetAutoanswerContentData

import logging

logger = logging.getLogger(__name__)
answer_setting_router = Router()

class AutoanswerState(StatesGroup):
    waiting_text = State()
    waiting_image = State()
    waiting_audio = State()
    waiting_sticker = State()



@answer_setting_router.message(Command("start"))
async def on_start(message: Message, database: Database, markup_builder: MarkupBuilder, text_builder: TextBuilder):

    if message.from_user is None:
        logger.warning(f"User from message in start handler is NONE, chat_id = {message.chat.id}")
        return

    user_id = message.from_user.id
    user = await database.get_user(user_id)
    if user is None:
        logger.warning(f"User from database in start handler is NONE, chat_id = {message.chat.id}")
        return

    allowed_answer_content: str = user["allowed_answer_content"]
    markup = markup_builder.autoanswer_setting(allowed_answer_content)
    table = text_builder.autoanswer_setting(user, allowed_answer_content)

    await message.answer_rich(table, reply_markup=markup)

@answer_setting_router.message(Command("cancel"))
async def on_comman_cancel(message: Message, state: FSMContext):
    if await state.get_state() is None:
        logger.warning(f"Callback without message chat_id = {message.chat.id}")
        return
    await state.clear()
    await message.answer("canceled")

@answer_setting_router.callback_query(F.data == "show_autoanswer")
async def on_show_autoanswer(callback: CallbackQuery, database: Database, autoanswer: Autoanswer, bot: Bot):
    if callback.message is None:
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return

    user_id = callback.from_user.id
    user = await database.get_user(user_id)

    if user is None:
        logger.warning(f"User from database is NONE, user_id = {user_id}")
        return

    content = list(map(bool, str(user["allowed_answer_content"])))
    allowed_answer_content: dict[str, bool] = {
        "text": content[0],
        "image": content[1],
        "audio": content[2],
        "sticker": content[3]
    }

    messages = []

    if allowed_answer_content["sticker"] is not None and user["answer_sticker_id"] is not None:
        sticker_message = await bot.send_sticker(user_id, user["answer_sticker_id"])
        messages.append(sticker_message.message_id)

    if allowed_answer_content["image"] is not None and user["answer_image_id"] is not None:
        if allowed_answer_content["text"] is not None and user["answer_text"] is not None:
            photo_message = await bot.send_photo(user_id, user["answer_image_id"], caption=user["answer_text"])
        else:
            photo_message = await bot.send_photo(user_id, user["answer_image_id"])
        messages.append(photo_message.message_id)

    elif allowed_answer_content["text"] is not None and user["answer_text"] is not None:
        text_message = await bot.send_message(user_id, user["answer_text"])
        messages.append(text_message.message_id)

    if allowed_answer_content["audio"] is not None and user["answer_audio_id"] is not None:
        audio_message = await bot.send_audio(user_id, user["answer_audio_id"])
        messages.append(audio_message.message_id)

    if messages != []:
        return

    await bot.send_message(user_id, "You have no answer or it has blocked")


@answer_setting_router.callback_query(SetAutoanswerContentData.filter(F.content == "text"))
async def on_set_autoanswer_text(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    if callback.message is None:
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return
    await state.set_state(AutoanswerState.waiting_text)
    await callback.message.answer("Send the text for autoanswer")

@answer_setting_router.callback_query(SetAutoanswerContentData.filter(F.content == "image"))
async def on_set_autoanswer_image(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    if callback.message is None:
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return
    await state.set_state(AutoanswerState.waiting_image)
    await callback.message.answer("Send the image for autoanswer")

@answer_setting_router.callback_query(SetAutoanswerContentData.filter(F.content == "audio"))
async def on_set_autoanswer_audio(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    if callback.message is None:
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return
    await state.set_state(AutoanswerState.waiting_audio)
    await callback.message.answer("Send the audio for autoanswer")

@answer_setting_router.callback_query(SetAutoanswerContentData.filter(F.content == "sticker"))
async def on_set_autoanswer_sticker(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    if callback.message is None:
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return
    await state.set_state(AutoanswerState.waiting_sticker)
    await callback.message.answer("Send the sticker for autoanswer")


@answer_setting_router.callback_query(ChangeAutoanswerContentData.filter())
async def on_change_autoanswer_content_state(callback: CallbackQuery, callback_data: ChangeAutoanswerContentData, bot: Bot, database: Database, markup_builder: MarkupBuilder, text_builder: TextBuilder):
    await callback.answer()
    if callback.message is None:
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return
    user = await database.get_user(callback.from_user.id)
    if user is None:
        logger.warning(f"User from database is NONE, user_id = {callback.from_user.id}")
        return
    content: dict[str, int] = {
        "text": 0,
        "image": 1,
        "audio": 2,
        "sticker": 3,
    }

    allowed_answer_content = list(user["allowed_answer_content"])
    allowed_answer_content[content[callback_data.content]] = "0" if bool(int(user["allowed_answer_content"][content[callback_data.content]])) else "1"

    allowed_answer_content = "".join(allowed_answer_content)
    await database.set_allowed_content(callback.from_user.id, allowed_answer_content)

    markup = markup_builder.autoanswer_setting(allowed_answer_content)
    table = text_builder.autoanswer_setting(user, allowed_answer_content)

    await bot.send_rich_message(callback.message.chat.id, table, reply_markup=markup)




@answer_setting_router.message(AutoanswerState.waiting_text, F.text, ~F.text.startswith("/"))
async def on_got_text_for_autoanswer(message: Message, state: FSMContext, database: Database):
    if message.text is None:
        return
    if not len(message.text) < 500:
        await message.answer("Text is too long")
        return

    user = message.from_user
    if user is None:
        logger.warning(f"User from message is NONE, chat_id = {message.chat.id}")
        return

    await database.set_answer_text(user.id, message.text)
    await state.clear()
    await message.answer("New answer text saved")


@answer_setting_router.message(AutoanswerState.waiting_image, F.photo)
async def on_got_image_for_autoanswer(message: Message, state: FSMContext, database: Database):
    if message.photo is None:
        return

    user = message.from_user
    if user is None:
        logger.warning(f"User from message is NONE, chat_id = {message.chat.id}")
        return

    await database.set_answer_image(user.id, message.photo[-1].file_id)
    await state.clear()
    await message.answer("New answer photo saved")


@answer_setting_router.message(AutoanswerState.waiting_audio, F.audio)
async def on_got_audio_for_autoanswer(message: Message, state: FSMContext, database: Database):
    if not message.audio:
        return

    user = message.from_user
    if user is None:
        logger.warning(f"User from message is NONE, chat_id = {message.chat.id}")
        return

    await database.set_answer_audio(user.id, message.audio.file_id)
    await state.clear()
    await message.answer("New answer audio saved")


@answer_setting_router.message(AutoanswerState.waiting_sticker, F.sticker)
async def on_got_sticker_for_autoanswer(message: Message, state: FSMContext, database: Database):
    if not message.sticker:
        return

    user = message.from_user
    if user is None:
        logger.warning(f"User from message is NONE, chat_id = {message.chat.id}")
        return

    await database.set_answer_sticker(user.id, message.sticker.file_id)
    await state.clear()
    await message.answer("New answer sticker saved")


@answer_setting_router.message(AutoanswerState.waiting_text)
async def wrong_input_text(message: Message):
    await message.answer("Wrong input, type text or /cancel")

@answer_setting_router.message(AutoanswerState.waiting_image)
async def wrong_input_image(message: Message):
    await message.answer("Wrong input, send image or /cancel")

@answer_setting_router.message(AutoanswerState.waiting_audio)
async def wrong_input_audio(message: Message):
    await message.answer("Wrong input, send audio or /cancel")

@answer_setting_router.message(AutoanswerState.waiting_sticker)
async def wrong_input_sticker(message: Message):
    await message.answer("Wrong input, send sticker or /cancel")
