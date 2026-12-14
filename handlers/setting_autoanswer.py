import logging

from aiogram import Bot, F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InputMediaPhoto, InputRichMessage, InputRichMessageMedia, Message

from utils import models
from utils.callback_data import ChangeAutoanswerAllowData, SetAutoanswerContentData
from utils.database import Database
from utils.generator import *

logger: logging.Logger = logging.getLogger(__name__)
setting_answer_router: Router = Router()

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




@setting_answer_router.message(Command("cancel"))
async def on_command_cancel(message: Message, state: FSMContext) -> None:

    if await state.get_state() is None:
        return

    await state.clear()
    await message.answer("cancelled")






@setting_answer_router.callback_query(F.data == "show_autoanswer")
async def on_callback_show_autoanswer(callback: CallbackQuery, database: Database, bot: Bot) -> None:
    await callback.answer()

    message = callback.message
    if not isinstance(message, Message):
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return

    user_id: int = callback.from_user.id
    user: models.User = await database.get_user(user_id)

    only_allowed_content: models.AnswerContent = user.answer_content.only_allowed(user.allowed_answer_content)

    message_ids: list[int] = []
    try:
        await message.delete()
    except:
        pass

    if only_allowed_content.sticker is not None:
        sticker_message = await bot.send_sticker(user_id, only_allowed_content.sticker)
        message_ids.append(sticker_message.message_id)

    if only_allowed_content.image is not None:
        if only_allowed_content.text is not None:
            photo_message = await bot.send_photo(user_id, only_allowed_content.image, caption=only_allowed_content.text + "\n\n<i><u>Autoanswer via @fuzzyteestbot</u></i>", parse_mode="html")
        else:
            photo_message = await bot.send_photo(user_id, only_allowed_content.image)
        message_ids.append(photo_message.message_id)

    elif only_allowed_content.text is not None:
        text_message = await bot.send_message(user_id, only_allowed_content.text + "\n\n<i><u>Autoanswer via @fuzzyteestbot</u></i>", parse_mode="html")
        message_ids.append(text_message.message_id)

    if only_allowed_content.audio is not None:
        audio_message = await bot.send_audio(user_id, only_allowed_content.audio)
        message_ids.append(audio_message.message_id)

    if message_ids != []:
        return

    await bot.send_message(user_id, "Auto answer was not specified or was blocked")





@setting_answer_router.callback_query(SetAutoanswerContentData.filter())
async def on_callback_set_autoanswer_content(callback: CallbackQuery, callback_data: SetAutoanswerContentData, state: FSMContext, database: Database) -> None:
    await callback.answer()

    message = callback.message
    if not isinstance(message, Message):
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return

    try:
        await message.delete()
    except:
        pass
    content_type = callback_data.content
    await state.set_state(content_to_state[content_type])

    user_id = callback.from_user.id
    user: models.User = await database.get_user(user_id)
    answer_content = user.answer_content

    if content_type == "text" and answer_content.text is not None:
        await message.answer(answer_content.text, parse_mode="html")
    elif content_type == "image" and answer_content.image is not None:
        await message.answer_photo(answer_content.image)
    elif content_type == "audio" and answer_content.audio is not None:
        await message.answer_audio(answer_content.audio)
    elif content_type == "sticker" and answer_content.sticker is not None:
        await message.answer_sticker(answer_content.sticker)

    await message.answer(f"Send the {content_type} for autoanswer, your current {content_type}:")





@setting_answer_router.message(StateFilter(AutoanswerState))
async def on_got_content_for_autoanswer(message: Message, state: FSMContext, database: Database):

    user = message.from_user
    if user is None:
        logger.warning(f"User from message is NONE, chat_id = {message.chat.id}")
        return
    current_state = await state.get_state()
    user_id = user.id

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
    await message.answer("New answer saved successfully")


    user_from_db: models.User = await database.get_user(user_id)
    allowed_answer_content: models.AllowedContent = user_from_db.allowed_answer_content
    markup: InlineKeyboardMarkup = markup_autoanswer_setting(allowed_answer_content)
    table: InputRichMessage = text_autoanswer_setting(user_from_db, allowed_answer_content)
    await message.answer_rich(table, reply_markup=markup)



@setting_answer_router.callback_query(F.data == "configure_answer")
async def on_callback_setting_answer(callback: CallbackQuery, database: Database) -> None:
    await callback.answer()

    message = callback.message
    if not isinstance(message, Message):
        logger.warning("Callback without message in setting_answer")
        return

    try:
        await message.delete()
    except:
        pass

    user_id: int = callback.from_user.id
    user: models.User = await database.get_user(user_id)

    allowed_answer_content: models.AllowedContent = user.allowed_answer_content

    markup: InlineKeyboardMarkup = markup_autoanswer_setting(allowed_answer_content)
    table: InputRichMessage = text_autoanswer_setting(user, allowed_answer_content)

    await message.answer_rich(table, reply_markup=markup)



@setting_answer_router.callback_query(F.data == "help")
async def on_callback_help(callback: CallbackQuery):
    await callback.answer()

    message = callback.message
    if not isinstance(message, Message):
        logger.warning("Callback without message in setting_answer")
        return

    try:
        await message.delete()
    except:
        pass

    markup = markup_for_start(help=False)
    html = InputRichMessage(html=
"""
<img src='tg://photo?id=pic1'/>

<p><h1><b>HELP MESSAGE</b></h1></p>
<p><i>To start using the bot, you need to go to</i></p>
<p><i><b>Telegram Settings -> Account -> Chat automation</b></i></p>
<p><i>and enter <b>@fuzzyteestbot</b>, and then</i></p>
<p><i>click on the <tg-button type='callback_data' data='configure_answer' style='primary'>Configure</tg-button> button</i></p>
""", media=[InputRichMessageMedia(id="pic1", media=InputMediaPhoto(media="AgACAgIAAxkBAAIFCGsfFN4jXvW8Z_QiyFIv3TylXFUTAAIzLmsbwv74SBKF1gf4NwmJAQADAgADeQADPQQ"))])
    
    await message.answer_rich(rich_message=html, reply_markup=markup)




@setting_answer_router.message(Command("start"))
async def on_command_start(message: Message):
    markup = markup_for_start()
    html = InputRichMessage(html=
"""
<p><h1><b>START MESSAGE</b></h1><p>
<p><i>Hello, I`m an autoanswer bot created by <tg-button type='url' url='https://t.me/fuz2y' style='primary'>Fuzzy</tg-button></i></p>
<p><i>Here you can configure your own autoanswer</i></p>
<p><i>Click <tg-button type='callback_data' data='help' style='success'>help</tg-button> to learn how to enable autoanswer</i></p>
<p><i>Or ckick <tg-button type='callback_data' data='configure_answer' style='danger'>configure</tg-button> to set it up</i></p>
""")

    await message.answer_rich(html, reply_markup=markup)


@setting_answer_router.callback_query(ChangeAutoanswerAllowData.filter())
async def on_change_autoanswer_content_state(callback: CallbackQuery, callback_data: ChangeAutoanswerAllowData, bot: Bot, database: Database) -> None:
    await callback.answer()

    message = callback.message
    if not isinstance(message, Message):
        logger.warning(f"Callback without message user_id = {callback.from_user.id}")
        return

    user_id: int = callback.from_user.id
    user: models.User = await database.get_user(user_id)
    content_type = callback_data.content

    allowed_answer_content: models.AllowedContent = user.allowed_answer_content.toggle(content_type=content_type)

    await database.set_allowed_content(callback.from_user.id, allowed_answer_content.as_str())

    markup = markup_autoanswer_setting(allowed_answer_content)
    table = text_autoanswer_setting(user, allowed_answer_content)

    await message.edit_text(rich_message=table, reply_markup=markup)
