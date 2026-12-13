from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup, InputRichMessage

from aiosqlite import Row

from utils.callback_data import SetAutoanswerContentData, ChangeAutoanswerContentData


def markup_autoanswer_setting(allowed_answer_content: str) -> InlineKeyboardMarkup:

    is_allowed: dict[str, str] = {
        "text": '✅' if bool(int(allowed_answer_content[0])) else '❌',
        "image": '✅' if bool(int(allowed_answer_content[1])) else '❌',
        "audio": '✅' if bool(int(allowed_answer_content[2])) else '❌',
        "sticker": '✅' if bool(int(allowed_answer_content[3])) else '❌',
    }

    builder = InlineKeyboardBuilder()
    builder.button(text="Text", callback_data=SetAutoanswerContentData(content="text"))
    builder.button(text=is_allowed["text"], callback_data=ChangeAutoanswerContentData(content="text"))
    builder.button(text="Image", callback_data=SetAutoanswerContentData(content="image"))
    builder.button(text=is_allowed["image"], callback_data=ChangeAutoanswerContentData(content="image"))
    builder.button(text="Audio", callback_data=SetAutoanswerContentData(content="audio"))
    builder.button(text=is_allowed["audio"], callback_data=ChangeAutoanswerContentData(content="audio"))
    builder.button(text="Sticker", callback_data=SetAutoanswerContentData(content="sticker"))
    builder.button(text=is_allowed["sticker"], callback_data=ChangeAutoanswerContentData(content="sticker"))
    builder.button(text="Show my autoanswer", callback_data="show_autoanswer")
    builder.adjust(2)

    return builder.as_markup()



def text_autoanswer_setting(user: Row, allowed_answer_content: str) -> InputRichMessage:

    content = {
        "text": user["answer_text"] if len(user["answer_text"]) < 25 else user["answer_text"][:25] + "...",
        "image": user["answer_image_id"] if len(user["answer_image_id"]) < 25 else user["answer_image_id"][:25] + "...",
        "audio": user["answer_audio_id"] if len(user["answer_audio_id"]) < 25 else user["answer_audio_id"][:25] + "...",
        "sticker": user["answer_sticker_id"] if len(user["answer_sticker_id"]) < 25 else user["answer_sticker_id"][:25] + "..."
    }

    table = InputRichMessage(html=f"""
<table bordered>

    <tr>    <th><b>Field</b></th>              <th><b>Item<b></th>                           <th><b>Enabled</b></th>    </tr>

    <tr>    <td align='center'><b>Text</b></td>               <td><i>{content["text"]}</i></td>                <td align='center'><i>{str(bool(int(allowed_answer_content[0]))).upper()}</i></td>       </tr>
    <tr>    <td align='center'><b>Image</b></td>              <td><i>{content["image"]}</i></td>               <td align='center'><i>{str(bool(int(allowed_answer_content[1]))).upper()}</i></td>      </tr>
    <tr>    <td align='center'><b>Audio</b></td>              <td><i>{content["audio"]}</i></td>               <td align='center'><i>{str(bool(int(allowed_answer_content[2]))).upper()}</i></td>      </tr>
    <tr>    <td align='center'><b>Sticker</b></td>            <td><i>{content["sticker"]}</i></td>             <td align='center'><i>{str(bool(int(allowed_answer_content[3]))).upper()}</i></td>    </tr>

</table>
    """)
    return table
