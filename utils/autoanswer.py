from aiosqlite import Row
from typing import Any

import time
import logging

logger = logging.getLogger(__name__)

class Autoanswer:
    def __init__(self) -> None:
        self.data: dict[int, dict[str, Any]] = {}


    def can_send_answer(self, owner: Row, sender_id: int) -> bool:

        owner_id = owner["user_id"]
        if owner_id not in self.data:
            self.data[owner_id] = {
                "cooldown_answer": owner["cooldown_answer"],
                "cooldown_owner_update": owner["cooldown_owner_update"],
                "last_update": 0.0,
                "sendwers": {}
            }

        if sender_id == owner_id:
            self.data[owner_id]["owner_last_update"] = time.time()
            logger.warning("Owner_id == sender_id in answer, return False")
            return False

        if sender_id not in self.data[owner_id]["senders"]:
            self.data[owner_id]["senders"][sender_id] = {
                "last_answer": 0.0,
                "messages": []
            }

        if time.time() - self.data[owner_id]["owner_last_update"] < self.data[owner_id]["cooldown_owner_update"]:
            return False

        return time.time() - self.data[owner_id]["senders"][sender_id]["last_answer"] < self.data[owner_id]["cooldown_answer"]



    def get_messages(self, owner: Row, sender_id: int) -> list[int]:

        owner_id = owner["user_id"]
        if owner_id not in self.data:
            self.data[owner_id] = {
                "cooldown_answer": owner["cooldown_answer"],
                "cooldown_owner_update": owner["cooldown_owner_update"],
                "last_update": 0.0,
                "sendwers": {}
            }

        if sender_id not in self.data[owner_id]["senders"]:
            self.data[owner_id]["senders"][sender_id] = {
                "last_answer": 0.0,
                "messages": []
            }

        return self.data[owner_id]["senders"][sender_id]["messages"]



    def register_autonswer(self, owner: Row, sender_id: int, messages: list[int]) -> None:

        owner_id = owner["uer_id"]
        if owner_id not in self.data:
            self.data[owner_id] = {
                "cooldown_answer": owner["cooldown_answer"],
                "cooldown_owner_update": owner["cooldown_owner_update"],
                "last_update": 0.0,
                "sendwers": {}
            }

        self.data[owner_id]["senders"][sender_id] = {
            "last_answer": 0.0,
            "messages": []
        }
