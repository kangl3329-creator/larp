from sqlmodel import SQLModel, Field
from typing import Optional
from app.utils.sql_op import get_engine
from datetime import datetime
from zoneinfo import ZoneInfo
utc8 = ZoneInfo("Asia/Shanghai")

class GameToken(SQLModel, table=True):
    __tablename__ = 't_game_token'
    id: Optional[int] = Field(default=None, primary_key=True)
    token: str = Field(default=None)
    class_name: str= Field(default=None)
    expire_time: datetime = Field(nullable=False)
    create_at: datetime = Field(
        default_factory=lambda: datetime.now(utc8), nullable=False)


if __name__ == '__main__':
    SQLModel.metadata.create_all(get_engine())
