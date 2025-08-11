import json
from sqlmodel import Session
from app.utils.tools import get_root_path, get_json_file
from app.utils.sql_op import get_engine
from app.models.GameAction import GameAction
from app.interface.scene import Scene
import time


engine = get_engine()
def npc_state(game_name: str = 'lixinsha', user_role: str = None, game_id: str = None) -> None:
    role_list = ['red_side', 'blue_side', 'neutral_side']
    role_list.remove(user_role)
    scene_map = get_json_file('data/lixinsha-scene.json')
    data_list = []
    for scene_name in scene_map:
        scene_map[scene_name] = Scene(**scene_map[scene_name])
        for msg in scene_map[scene_name].msg:
            if msg.role in role_list and len(msg.choices) > 0:
                if msg.role == 'red_side' or msg.role == 'blue_side':
                    state_id = f'{msg.choices[0].state},{msg.choices[1].state}'
                else:
                    state_id = msg.choices[2].state
                data_list.append({
                    'game_id': game_id,
                    'node_name': scene_name,
                    'role_name': msg.role,
                    'state_id': state_id,
                    'user_id': f'{msg.role}_npc'
                })
                # write_state2db(role_name=msg.role, state_id=state_id, game_id=game_id, node_name=scene_name)
    
    write_state2db_bulk(data_list=data_list)


def write_state2db_bulk(data_list: list=[]):
    with Session(engine) as session:
        session.bulk_insert_mappings(GameAction, data_list)
        session.commit()
        

def write_state2db(role_name: str = None, state_id: str = None, game_id: str = None, node_name: str = None):
    with Session(engine) as session:
        new_action = GameAction(
                game_id=game_id,
                node_name=node_name,
                role_name=role_name,
                state_id=state_id,
                user_id=f'{role_name}_npc'
            )
        session.add(new_action)
        session.commit()