from sqlmodel import SQLModel, Field
from typing import Optional
from app.utils.sql_op import get_engine
from datetime import datetime
from zoneinfo import ZoneInfo
utc8 = ZoneInfo("Asia/Shanghai")

class GameAction(SQLModel, table=True):
    __tablename__ = 't_game_action'
    id: Optional[int] = Field(default=None, primary_key=True)
    game_id: str = Field(default=None)
    user_id: int = Field(default=None)
    node_name: str = Field(default=None)
    role_name: str = Field(default=None)
    state_id: str = Field(default=None)
    active: bool = Field(default=True)
    create_at: datetime = Field(
        default_factory=lambda: datetime.now(utc8), nullable=False)


if __name__ == '__main__':
    SQLModel.metadata.create_all(get_engine())
