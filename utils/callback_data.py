from aiogram.filters.callback_data import CallbackData


class SetAutoanswerContentData(CallbackData, prefix="set_autoanswer_content"):
    content: str

class ChangeAutoanswerAllowData(CallbackData, prefix="change_autoanswer_content"):
    content: str
