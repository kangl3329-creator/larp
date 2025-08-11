import warnings
from fastapi import WebSocket, WebSocketDisconnect, APIRouter, Query, Body, File, UploadFile
from app.service.game_room import GameRoom
from app.service.state_engine import StateEngine, StateRes
from app.models.GameAction import GameAction
from app.interface.scene import Scene
from app.utils.tools import get_config
from app.widget.lixinsha import score2multitable, count_score
from typing import Dict, Tuple, Optional
import logging
logging.getLogger("sqlalchemy.engine").setLevel(logging.ERROR)
warnings.simplefilter("ignore")

router = APIRouter()


class Context():
    game_rooms: Dict[str, GameRoom] = {}
    engines: Dict[str, StateEngine] = {}

    @classmethod
    def get_or_create_game(cls, game_id: str = None, user_id: str = None) -> Tuple[GameRoom, StateEngine]:
        if game_id is None or game_id not in Context.game_rooms:
            if game_id:
                game_room = GameRoom(game_id=game_id)
            else:
                game_room = GameRoom()
            game_id = game_room.game_id
            Context.engines[game_id] = StateEngine(
                game_id=game_id, user_id=user_id)
            Context.game_rooms[game_id] = game_room
        return Context.game_rooms[game_id], Context.engines[game_id]


@router.post('/create_game')
async def create_game():
    game_room, _ = Context.get_or_create_game()
    return {
        'game_id': game_room.game_id
    }

@router.post('/create_token')
def create_token(data = Body(...)):
    expire_hour = data.get('expire_hour', 2)
    class_name = data.get('class_name') # class_name 是必需的，所以不设默认值
    gr = GameRoom()
    token = gr.gen_game_token(expire_hour=expire_hour, class_name=class_name)
    config = get_config()
    url = config['game']['game_url']
    return {
        'game_link': f'{url}#/entrance?token={token}'
    }


@router.post('/reload_scene_map')
async def reload_scene_map(file: Optional[UploadFile] = File(None)):
    resp = {}
    res = StateEngine.overwritten_scene_map(file=file)
    resp['overwritten'] = res
    engines = Context.engines
    res = []

    for room_id, engine in engines.items():
        _res = engine.reload_scene_map(file=file)
        res.append(_res)
    resp['reload'] = res
    return resp


@router.get('/test')
def test():
    return 'hello world get method'


@router.post('/get_active_game')
def get_game_action(username: str = Body(...), phone_number: str = Body(...)):
    gr = GameRoom()
    gameAction: GameAction = gr.get_game_action_by_phone(
        phone_number=phone_number, username=username)
    if gameAction is None:
        return None
    return {
        'game_id': gameAction.game_id,
        'user_id': gameAction.user_id,
        'role_name': gameAction.role_name
    }


@router.post('/count_score')
def count_action():
    count_score()
    score2multitable()
    return 'success'


@router.websocket("/game_communicate")
async def websocket_endpoint(websocket: WebSocket, game_id: str = Query(...), user_id: str = Query(...), role_name: str = Query(...),token: str = Query(...)):
    game_room, state_engine = Context.get_or_create_game(
        game_id=game_id, user_id=user_id)
    await websocket.accept()
    if game_room.players.get(user_id) is None:
        await game_room.add_player(
            user_id=user_id, role_name=role_name, websocket=websocket, token=token)
    else:
        game_room.players.get(user_id).websocket = websocket
    # 发送当前场景的选项、素材
    scene = state_engine.scene_map[state_engine.scene_name]
    state_engine.scene_shim_wrapper(
        scene=scene, role_name=role_name, user_id=user_id)
    await game_room.send_scene(scene)
    # 发送当前状态
    state_res = state_engine.get_state_res()
    await websocket.send_json(state_res.model_dump())
    try:
        while True:
            message = await websocket.receive_json()
            if message.get('type') == 'ping':
                await websocket.send_json({'msg_type': 'pong'})
            else:
                state_engine.shim_wrapper(
                    user_id=user_id, message=message, player=game_room.players[user_id])
                # 广播玩家的action
                role_name = game_room.players[user_id].role_name
                next_scene: Scene = state_engine.transition(
                    user_id=user_id, action_state=message.get('action_state'), action_role=role_name)
                if state_res.state_full:
                    # 所要求的玩家全部选择完毕，发送下一个场景
                    await game_room.send_scene(next_scene)
                    if next_scene.node_type == 'end':
                        if game_id in Context.game_rooms:
                            del Context.game_rooms[game_id]
                            del Context.engines[game_id]
                        break
                else:
                    pass
    except WebSocketDisconnect:
        pass
        # game_room.remove_player(f'{game_id}_{user_id}')


if __name__ == '__main__':
    reload_scene_map()
