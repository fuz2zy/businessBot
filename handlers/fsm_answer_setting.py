import logging

from aiogram import Bot, F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InputRichMessage, Message

from utils import models
from utils.callback_data import ChangeAutoanswerAllowData, SetAutoanswerContentData
from utils.database import Database
from utils.generator import markup_autoanswer_setting, text_autoanswer_setting

logger: logging.Logger = logging.getLogger(__name__)
answer_setting_router: Router = Router()

class AutoanswerState(StatesGroup):
    waiting_text: State = State()
    waiting_image: State = State()
    waiting_audio: State = State()
    waiting_sticker: State = State()

content_to_state: dict[str, State] = {
    "text": AutoanswerState.waiting_text,
    "image": AutoanswerState.waiting_image,
    "audio": AutoanswerState.waiting_audio,
    "sticker": AutoanswerState.waiting_sticker,
}

content_to_index: dict[str, int] = {
    "text": 0,
    "image": 1,
    "audio": 2,
    "sticker": 3,
}

@answer_setting_router.message(Command("start"))
async def on_command_start(message: Message, database: Database) -> None:

    if message.from_user is None:
        logger.warning(f"User from message in start handler is NONE, chat_id = {message.chat.id}")
        return

    user_id: int = message.from_user.id
    user: models.User = await database.get_user(user_id)

    allowed_answer_content: models.AllowedContent = user.allowed_answer_content

    markup: InlineKeyboardMarkup = markup_autoanswer_setting(allowed_answer_content)
    table: InputRichMessage = text_autoanswer_setting(user, allowed_answer_content)

    await message.answer_rich(table, reply_markup=markup)






@answer_setting_router.message(Command("cancel"))
async def on_command_cancel(message: Message, state: FSMContext) -> None:

    if await state.get_state() is None:
        return

    await state.clear()
    await message.answer("canceled")






@answer_setting_router.callback_query(F.data == "show_autoanswer")
async def on_callback_show_autoanswer(callback: CallbackQuery, database: Database, bot: Bot) -> None:
    await callback.answer()

    if callback.message is None:
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return

    user_id = callback.from_user.id
    user: models.User = await database.get_user(user_id)

    only_allowed_content = models.AllowedContent = user.answer_content.only_allowed(user.allowed_answer_content)

    message_ids: list[int] = []

    if only_allowed_content.sticker is not None:
        sticker_message = await bot.send_sticker(user_id, only_allowed_content.sticker)
        message_ids.append(sticker_message.message_id)

    if only_allowed_content.image is not None:
        if only_allowed_content.text is not None:
            photo_message = await bot.send_photo(user_id, only_allowed_content.image, caption=only_allowed_content.text)
        else:
            photo_message = await bot.send_photo(user_id, only_allowed_content.image)
        message_ids.append(photo_message.message_id)

    elif only_allowed_content.text is not None:
        text_message = await bot.send_message(user_id, only_allowed_content.text)
        message_ids.append(text_message.message_id)

    if only_allowed_content.audio is not None:
        audio_message = await bot.send_audio(user_id, only_allowed_content.audio)
        message_ids.append(audio_message.message_id)

    if message_ids != []:
        return

    await bot.send_message(user_id, "You have no answer or it has blocked")







@answer_setting_router.callback_query(SetAutoanswerContentData.filter())
async def on_callback_set_autoanswer_content(callback: CallbackQuery, callback_data: SetAutoanswerContentData, state: FSMContext) -> None:
    await callback.answer()

    if callback.message is None:
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return

    content_type = callback_data.content
    await state.set_state(content_to_state[content_type])
    await callback.message.answer(f"Send the {content_type} for autoanswer")







@answer_setting_router.callback_query(ChangeAutoanswerAllowData.filter())
async def on_change_autoanswer_content_state(callback: CallbackQuery, callback_data: ChangeAutoanswerAllowData, bot: Bot, database: Database) -> None:
    await callback.answer()

    if callback.message is None:
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return

    user_id: int = callback.from_user.id
    user: models.User = await database.get_user(user_id)
    content_type = callback_data.content

    allowed_answer_content: models.AllowedContent = user.allowed_answer_content.toggle(content_type=content_type)

    await database.set_allowed_content(callback.from_user.id, allowed_answer_content.as_str())

    markup = markup_autoanswer_setting(allowed_answer_content)
    table = text_autoanswer_setting(user, allowed_answer_content)

    await bot.send_rich_message(callback.message.chat.id, table, reply_markup=markup)




@answer_setting_router.message(StateFilter(AutoanswerState))
async def on_got_content_for_autoanswer(message: Message, state: FSMContext, database: Database):

    user = message.from_user
    if user is None:
        logger.warning(f"User from message is NONE, chat_id = {message.chat.id}")
        return
    current_state = await state.get_state()

    if current_state == AutoanswerState.waiting_text:
        if message.text is None:
            await message.answer("Wrong input, type text or /cancel")
            return
        if len(message.text) > 500:
            await message.answer("Too long text, type max 500 symbols")
            return
        await database.set_answer_text(user.id, message.text)

    elif current_state == AutoanswerState.waiting_image:
        if message.photo is None:
            await message.answer("Wrong input, send image or /cancel")
            return
        await database.set_answer_image(user.id, message.photo[-1].file_id)

    elif current_state == AutoanswerState.waiting_audio:
        if message.audio is None:
            await message.answer("Wrong input, send audio or /cancel")
            return
        await database.set_answer_audio(user.id, message.audio.file_id)

    elif current_state == AutoanswerState.waiting_sticker:
        if message.sticker is None:
            await message.answer("Wrong input, send sticker or /cancel")
            return
        await database.set_answer_sticker(user.id, message.sticker.file_id)
    else:
        await message.answer(f"Unknown state {current_state}")
        logger.warning(f"Unknown state {current_state}, user_id = {user.id}")

    await state.clear()
    await message.answer("New answer saved")
