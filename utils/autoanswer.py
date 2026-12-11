from aiosqlite import Row
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import User
from aiogram import Bot

import time

class Autoanswer:
    def __init__(self) -> None:

        self.last_autoanswer: dict[int, dict[int, list]] = {}
        self.cooldown: int = 60 * 60



    async def send_autoanswer(self, owner: Row, other_user: User, bot: Bot) -> None:
        other_user_id = other_user.id

        
        
        owner_id = owner["user_id"]

        if other_user_id == owner_id or other_user.is_bot:
            return

        owner_id = owner["user_id"]
        answer = owner["answer"]

        if other_user_id not in self.last_autoanswer[owner_id]:
            self.last_autoanswer[owner_id][other_user_id][0] = 0
        
        is_owner_active = True
        if is_owner_active:
            return 

        if time.monotonic() - self.last_autoanswer[owner_id][other_user_id][0] < self.cooldown:
            return 
        
        self.last_autoanswer[owner_id][other_user_id][0] = time.monotonic()

        for i in range(0, len(self.last_autoanswer[owner_id][other_user_id])):
            answer_id = self.last_autoanswer[owner_id][other_user_id][i]
            await bot.delete_message(other_user_id, answer_id)
        

        await bot.send_message(other_user_id, answer)
            
    
    
    
    




























        
    
