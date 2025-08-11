from app.models.User import User
from app.utils.sql_op import get_engine
from sqlmodel import Session
from typing import Dict, Any
from sqlmodel import select


engine = get_engine()


class LoginService:
    @staticmethod
    def login(username: str = '', phone_number: str = None) -> Dict[str, Any]:
        with Session(engine) as session:
            statement = select(User).where(User.username == username)
            user = session.exec(statement).first()
            if user is None:
                user = User(username=username, phone_number=phone_number)
                session.add(user)
                session.commit()
                session.refresh(user)
            else:
                user.phone_number = phone_number
                session.add(user)
                session.commit()
                session.refresh(user)
            return {
                'user_id': user.id,
                'username': user.username,
                'phone_number': user.phone_number,
            }
