from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardMarkup

from utils.callback_data import SetAutoanswerContentData, ChangeAutoanswerContentData

class MarkupBuilder:
    def __init__(self):
        pass

    def autoanswer_setting(self, allowed_answer_content: str) -> InlineKeyboardMarkup:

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
