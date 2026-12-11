from pathlib import Path
from aiosqlite import Connection
import aiosqlite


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
    
    async def get_user(self, connection_id: str) -> aiosqlite.Row | None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant get connections")
        async with self.conn.execute("SELECT * FROM conections WHERE connection_id = ?", (connection_id,)) as cur:
            return await cur.fetchone()

    async def get_connections(self) -> list[tuple]:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant get connections")
        async with self.conn.execute("SELECT * FROM connections") as cur:
            return [(row["connection_id"], row["user_id"]) async for row in cur]

    async def add_connection(self, connection_id: str, user_id: int) -> None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant get connection")
        await self.conn.execute("INSERT OR IGNORE INTO connections (connection_id, user_id, answer) VALUES (?, ?, ?)", (connection_id, user_id, "Автоответ не задан"))

    async def del_connection(self, connection_id: str) -> None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant del connection")
        await self.conn.execute("DELETE FROM connections WHERE connection_id = ?", (connection_id,))
        await self.conn.commit()

    async def _create_tables(self) -> None:
        if self.conn is None:
            raise RuntimeError("Connection closed, cant create tables")
        
        await self.conn.execute("CREATE TABLE IF NOT EXISTS connections(connection_id TEXT PRIMARY KEY, user_id INTEGER, answer TEXT)")
        await self.conn.commit()
    
    async def close(self) -> None:
        if self.conn is None:
            return
        await  self.conn.close()
        self.conn = None

