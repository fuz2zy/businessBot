from aiogram.types import InputRichMessage
from aiosqlite import Row

class TextBuilder:
    def __init__(self):
        pass

    def autoanswer_setting(self, user: Row, allowed_answer_content: str) -> InputRichMessage:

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
