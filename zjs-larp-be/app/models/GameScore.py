from sqlmodel import SQLModel, Field
from typing import Optional
from app.utils.sql_op import get_engine
from datetime import datetime
from zoneinfo import ZoneInfo
utc8 = ZoneInfo("Asia/Shanghai")

class GameScore(SQLModel, table=True):
    __tablename__ = 't_game_score'
    id: Optional[int] = Field(default=None, primary_key=True)
    game_id: str = Field(default=None)
    action_id: str = Field(default=None)
    user_id: int = Field(default=None)
    node_name: str = Field(default=None)
    chapter: str = Field(default=None)
    role_name: str = Field(default=None)
    state_id: str = Field(default=None)
    correct_state_id: str = Field(default=None)
    user_choices: str = Field(default=None)
    best_choices: str = Field(default=None)
    score: int = Field(default=None)
    create_at: datetime = Field(
        default_factory=lambda: datetime.now(utc8), nullable=False)


if __name__ == '__main__':
    SQLModel.metadata.create_all(get_engine())
