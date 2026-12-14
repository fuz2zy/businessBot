import logging
import time
from typing import Any

from utils import models

logger = logging.getLogger(__name__)

class Autoanswer:
    def __init__(self) -> None:
        self.data: dict[int, dict[str, Any]] = {}
        self.cooldown_answer = 3600
        self.cooldown_owner_status = 3600


    def can_send_answer(self, owner: models.User, sender_id: int) -> bool:

        owner_id = owner.user_id
        if owner_id not in self.data:
            self.data[owner_id] = {
                "cooldown_answer": self.cooldown_answer ,
                "cooldown_owner_update": self.cooldown_owner_status,
                "last_update": 0.0,
                "senders": {}
            }

        if sender_id == owner_id:
            self.data[owner_id]["last_update"] = time.time()
            return False

        if sender_id not in self.data[owner_id]["senders"]:
            self.data[owner_id]["senders"][sender_id] = {
                "last_answer": 0.0,
                "messages": []
            }

        if time.time() - self.data[owner_id]["last_update"] < self.data[owner_id]["cooldown_owner_update"]:
            return False

        return time.time() - self.data[owner_id]["senders"][sender_id]["last_answer"] > self.data[owner_id]["cooldown_answer"]



    def get_messages(self, owner: models.User, sender_id: int) -> list[int]:

        owner_id = owner.user_id
        if owner_id not in self.data:
            self.data[owner_id] = {
                "cooldown_answer": self.cooldown_answer,
                "cooldown_owner_update": self.cooldown_owner_status,
                "last_update": 0.0,
                "senders": {}
            }

        if sender_id not in self.data[owner_id]["senders"]:
            self.data[owner_id]["senders"][sender_id] = {
                "last_answer": 0.0,
                "messages": []
            }

        return self.data[owner_id]["senders"][sender_id]["messages"]



    def register_autonswer(self, owner: models.User, sender_id: int, messages: list[int]) -> None:

        owner_id = owner.user_id
        if owner_id not in self.data:
            self.data[owner_id] = {
                "cooldown_answer": self.cooldown_answer,
                "cooldown_owner_update": self.cooldown_owner_status,
                "last_update": 0.0,
                "senders": {}
            }

        self.data[owner_id]["senders"][sender_id] = {
            "last_answer": time.time(),
            "messages": messages
        }
