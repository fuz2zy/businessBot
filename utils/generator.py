from aiogram.types import InlineKeyboardMarkup, InputRichMessage
from aiogram.utils.keyboard import InlineKeyboardBuilder

from utils import models
from utils.callback_data import ChangeAutoanswerAllowData, SetAutoanswerContentData


def markup_autoanswer_setting(allowed_answer_content: models.AllowedContent) -> InlineKeyboardMarkup:

    is_allowed_smile: models.SmileAllowed = allowed_answer_content.as_smile()

    builder = InlineKeyboardBuilder()
    builder.button(text="Text", callback_data=SetAutoanswerContentData(content="text"))
    builder.button(text=is_allowed_smile.text, callback_data=ChangeAutoanswerAllowData(content="text"))

    builder.button(text="Image", callback_data=SetAutoanswerContentData(content="image"))
    builder.button(text=is_allowed_smile.image, callback_data=ChangeAutoanswerAllowData(content="image"))

    builder.button(text="Audio", callback_data=SetAutoanswerContentData(content="audio"))
    builder.button(text=is_allowed_smile.audio, callback_data=ChangeAutoanswerAllowData(content="audio"))

    builder.button(text="Sticker", callback_data=SetAutoanswerContentData(content="sticker"))
    builder.button(text=is_allowed_smile.sticker, callback_data=ChangeAutoanswerAllowData(content="sticker"))

    builder.button(text="Show my autoanswer", callback_data="show_autoanswer")
    builder.adjust(2)

    return builder.as_markup()

def markup_for_start(help: bool = True):
    builder = InlineKeyboardBuilder()
    builder.button(text="Configure", callback_data="configure_answer")
    if help:
        builder.button(text="Help", callback_data="help")
    builder.adjust(1)

    return builder.as_markup()


def text_autoanswer_setting(user: models.User, allowed_answer_content: models.AllowedContent) -> InputRichMessage:

    smile_allowed: models.SmileAllowed = allowed_answer_content.as_smile()
    answer_content25: models.AnswerContent = user.answer_content.is_having()

    table = InputRichMessage(html=f"""
<p><h1><b>CONFIGURE MESSAGE</b></h1></p>

<i>Here you can specify what you would like to include in your autoanswer</i>

<table bordered>

    <tr>    <th><b>Field</b></th>              <th><b>Item<b></th>                           <th><b>Enabled</b></th>    </tr>

    <tr>    <td align='center'><b>Text</b></td>               <td align='center'><b>{answer_content25.text}</b></td>                <td align='center'><i>{smile_allowed.text}</i></td>       </tr>
    <tr>    <td align='center'><b>Image</b></td>              <td align='center'><b>{answer_content25.image}</b></td>               <td align='center'><i>{smile_allowed.image}</i></td>      </tr>
    <tr>    <td align='center'><b>Audio</b></td>              <td align='center'><b>{answer_content25.audio}</b></td>               <td align='center'><i>{smile_allowed.audio}</i></td>      </tr>
    <tr>    <td align='center'><b>Sticker</b></td>            <td align='center'><b>{answer_content25.sticker}</b></td>             <td align='center'><i>{smile_allowed.sticker}</i></td>    </tr>

</table>
    """)
    return table
