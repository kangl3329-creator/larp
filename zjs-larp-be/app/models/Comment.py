from sqlmodel import SQLModel, Field
from sqlalchemy import Text, Column
from app.utils.sql_op import get_engine
from typing import Optional
from datetime import datetime
from zoneinfo import ZoneInfo
utc8 = ZoneInfo("Asia/Shanghai")

class Comment(SQLModel, table=True):
    __tablename__ = 't_comment'
    id: Optional[int] = Field(default=None, primary_key=True)
    node_name: str = Field(default=None)
    question: str = Field(default=None, max_length=255)
    user_choices_states: str = Field(default=None)
    user_choices: str = Field(default=None, max_length=1000)
    best_choices: str = Field(default=None, max_length=1000)
    reference: str = Field(default=None, max_length=5000)
    comment: str = Field(default=None)
    active: bool = Field(default=True)
    create_at: datetime = Field(
        default_factory=lambda: datetime.now(utc8), nullable=False)


if __name__ == '__main__':
    SQLModel.metadata.create_all(get_engine())

