from sqlmodel import SQLModel, Field
from typing import Optional
from app.utils.sql_op import get_engine
from datetime import datetime
from zoneinfo import ZoneInfo

utc8 = ZoneInfo("Asia/Shanghai")

class User(SQLModel, table=True):
    __tablename__ = 't_user'
    
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, nullable=True)
    phone_number: str = Field(unique=True, nullable=True)
    password: str = Field(nullable=True)
    create_at: datetime = Field(
        default_factory=lambda: datetime.now(utc8), nullable=False)

if __name__ == '__main__':
    SQLModel.metadata.create_all(get_engine())