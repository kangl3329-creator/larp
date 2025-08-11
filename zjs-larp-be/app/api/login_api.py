

import warnings
from fastapi import APIRouter, Body
from app.service.login import LoginService

import logging
from typing import Any
logging.getLogger("sqlalchemy.engine").setLevel(logging.ERROR)
warnings.simplefilter("ignore")


router = APIRouter()



@router.post('/login')
def create_game(user_name: str = Body(...), phone_number: str = Body(...)):
    res = LoginService.login(user_name, phone_number=phone_number)
    return res

@router.get('/login_test')
def test():
    return 'login test'