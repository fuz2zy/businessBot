from pathlib import Path
from aiosqlite import Connection, Row
import aiosqlite

import logging

logger = logging.getLogger(__name__)


class Database:
    def __init__(self, base_path: Path) -> None:
        self.path: Path = base_path / "data" / "business.db"
        self.conn: Connection | None = None


    async def connect(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.conn = await aiosqlite.connect(self.path)
            self.conn.row_factory = aiosqlite.Row
            await self._create_tables()


        except (aiosqlite.DatabaseError, OSError) as e:
            raise RuntimeError(f"Connect created with error: {e}") from e

    async def get_user(self, user_id: int) -> Row | None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant get connections")
        async with self.conn.execute(
            """
            INSERT INTO users (user_id)
            VALUES (?)
            ON CONFLICT DO UPDATE SET user_id = excluded.user_id
            RETURNING
            user_id, connection_id, cooldown_answer, cooldown_owner_status,
            answer_text, answer_image_id, answer_audio_id, answer_sticker_id, allowed_answer_content
            """, (user_id,)) as cur:
            row = await cur.fetchone()
        await self.conn.commit()
        return row


    async def set_allowed_content(self, user_id: int, allowed_answer_content: str) -> None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant set allowed contnt")
        await self.conn.execute(
            """
            INSERT INTO users (user_id, allowed_answer_content)
            VALUES (?, ?)
            ON CONFLICT DO UPDATE SET allowed_answer_content = excluded.allowed_answer_content
            """, (user_id, allowed_answer_content))
        await self.conn.commit()

    async def set_answer_text(self, user_id: int, answer_text: str) -> None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant set answer_text")
        await self.conn.execute(
            """
            INSERT INTO users (user_id, answer_text)
            VALUES (?, ?)
            ON CONFLICT DO UPDATE SET answer_text = excluded.answer_text
            """, (user_id, answer_text))
        await self.conn.commit()

    async def set_answer_image(self, user_id: int, file_id: str) -> None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant set answer_image_id")
        await self.conn.execute(
            """
            INSERT INTO users (user_id, answer_image_id)
            VALUES (?, ?)
            ON CONFLICT DO UPDATE SET answer_image_id = excluded.answer_image_id
            """, (user_id, file_id))
        await self.conn.commit()

    async def set_answer_audio(self, user_id: int, file_id: str) -> None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant set answer_audio_id")
        await self.conn.execute(
            """
            INSERT INTO users (user_id, answer_audio_id)
            VALUES (?, ?)
            ON CONFLICT DO UPDATE SET answer_audio_id = excluded.answer_audio_id
            """, (user_id, file_id))
        await self.conn.commit()

    async def set_answer_sticker(self, user_id: int, file_id: str) -> None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant set answer_sticker_id")
        await self.conn.execute(
            """
            INSERT INTO users (user_id, answer_sticker_id)
            VALUES (?, ?)
            ON CONFLICT DO UPDATE SET answer_sticker_id = excluded.answer_sticker_id
            """, (user_id, file_id))
        await self.conn.commit()



    async def add_connection(self, user_id: int, connection_id: str) -> None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant get connection")
        await self.conn.execute(
            """
            INSERT INTO users (user_id, connection_id)
            VALUES (?, ?)
            ON CONFLICT DO UPDATE SET connection_id = excluded.connection_id
            """, (user_id, connection_id))
        await self.conn.commit()

    async def del_connection(self, user_id: int) -> None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant del connection")
        await self.conn.execute(
            """
            INSERT INTO users (user_id)
            VALUES (?)
            ON CONFLICT DO UPDATE SET connection_id = NULL
            """, (user_id))
        await self.conn.commit()



    async def _create_tables(self) -> None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant create tables")
        await self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users(
            user_id INTEGER PRIMARY KEY,
            connection_id TEXT DEFAULT NULL,
            cooldown_answer INTEGER NOT NULL DEFAULT 3600,
            cooldown_owner_status INTEGER NOT NULL DEFAULT 3600,
            answer_text TEXT DEFAULT NULL,
            answer_image_id TEXT DEFAULT NULL,
            answer_audio_id TEXT DEFAULT NULL,
            answer_sticker_id TEXT DEFAULT NULL,
            allowed_answer_content TEXT NOT NULL DEFAULT 1111
            )
            """)
        await self.conn.commit()

    async def close(self) -> None:
        if self.conn is None:
            return
        await  self.conn.close()
        self.conn = None
