from typing import Dict
from fastapi import WebSocket
from sqlmodel import Session, select
from app.utils.sql_op import get_engine, get_config
from app.models.Game import Game
from app.models.GameAction import GameAction
from app.models.User import User
from app.models.GameToken import GameToken
from app.interface.player import Player
import uuid
from app.interface.scene import Scene
from app.service.state_engine import StateRes
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from typing import Dict, Optional # 1. 确保导入 Optional
utc8 = ZoneInfo("Asia/Shanghai")


class GameRoom:
    def __init__(self, game_id: str = None):
        self.engine = get_engine()
        if game_id is None:
            self.game_id = str(uuid.uuid1())
        else:
            self.game_id = game_id
        self.players: Dict[str, Player] = {}

    def gen_game_token(self, expire_hour, class_name: Optional[str] = None) -> str: # 1. 新增 class_name 参数
        config = get_config()
        if expire_hour is None:
            expiration_in_hour = float(config.get('game').get('token_active_time', 2))
        else:
            expiration_in_hour = float(expire_hour)
        # 生成8位随机字符串（大小写字母+数字）
        import random
        import string
        chars = string.ascii_letters + string.digits
        token = ''.join(random.choices(chars, k=8))

        # 创建token记录
        game_token = GameToken(
            token=token,
            class_name=class_name,
            expire_time=datetime.now(
                utc8) + timedelta(hours=expiration_in_hour),
        )
        # 写入数据库
        with Session(self.engine) as session:
            session.add(game_token)
            session.commit()
            session.refresh(game_token)

        return token

    async def add_player(self, user_id: str = None, role_name: str = None, websocket: WebSocket = None ,token: str = None ):
        player = Player(
            role_name=role_name,
            websocket=websocket
        )
        self.players[user_id] = player
        new_player = Game(
            user_id=user_id,
            role_name=role_name,
            game_id=self.game_id,
            token=token
        )
        with Session(self.engine) as session:
            session.add(new_player)
            session.commit()
            session.refresh(new_player)
        for player_id in self.players:
            player = self.players[player_id]
            await player.websocket.send_json({
                'msg_type': 'join',
                'msg': f'{role_name}已加入游戏'
            })

    def get_user_by_role(self, role_name: str = None) -> Player:
        for player_id in self.players:
            if self.players[player_id].role_name == role_name:
                return self.players[player_id]
        return None

    async def send_scene(self, scene: Scene):
        if scene.node_type == 'end':
            for player_id in self.players:
                player = self.players[player_id]
                await player.websocket.send_json(scene.msg[0].model_dump())
        else:
            for player_id in self.players:
                player = self.players[player_id]
            for item in scene.msg:
                if item.role == '*':
                    for player_id in self.players:
                        player = self.players[player_id]
                        await player.websocket.send_json(item.model_dump())
                    break
                else:
                    player = self.get_user_by_role(role_name=item.role)
                    if player is None:
                        continue
                    await player.websocket.send_json(item.model_dump())

    async def broadcast_choice(self, state_res: StateRes = None):
        for player_id in self.players:
            player = self.players[player_id]
            await player.websocket.send_json(state_res.model_dump())

    def get_game_action_by_phone(self, phone_number: str = None, username: str = None) -> GameAction:
        # 通过phone获取userid然后join到action表，查寻其最新的action
        config = get_config()
        game_active_time = int(config.get('game').get('game_active_time', 10))
        with Session(self.engine) as session:
            stmt = (
                select(GameAction)
                .join(User, User.id == GameAction.user_id, isouter=True)
                .where(
                    User.phone_number == phone_number,
                    User.username == username,
                    GameAction.create_at >= datetime.now(
                        utc8) - timedelta(minutes=game_active_time),
                )
                .order_by(GameAction.create_at.desc())
            )
            result = session.exec(stmt).first()
        return result


if __name__ == '__main__':
    # scene = Scene(type='end')
    # scene = scene.model_dump_json()
    gr = GameRoom()
    res = gr.get_game_action_by_phone(
        phone_number='13261539113', username='刘尚宇')
