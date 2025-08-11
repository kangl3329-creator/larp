from sqlmodel import SQLModel, Field
from app.utils.sql_op import get_engine
from typing import Optional
from datetime import datetime
from zoneinfo import ZoneInfo
utc8 = ZoneInfo("Asia/Shanghai")

class Game(SQLModel, table=True):
    __tablename__ = 't_game'
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(default=None)
    role_name: str = Field(default=None)
    token: str = Field(default=None)
    game_id: str = Field(default=None)
    script_id: int = Field(default=None)
    create_at: datetime = Field(
        default_factory=lambda: datetime.now(utc8), nullable=False)


if __name__ == '__main__':
    SQLModel.metadata.create_all(get_engine())

