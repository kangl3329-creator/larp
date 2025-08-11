from typing import Dict
import json
from sqlmodel import Session, select
from app.utils.tools import get_root_path, get_json_file
from app.utils.sql_op import get_engine
from app.models.GameAction import GameAction
from app.interface.scene import Scene
from app.interface.state import StateRes
from app.interface.player import Player
from data.transform import convert_px_to_rem
from starlette.types import Message
from copy import deepcopy
from fastapi import UploadFile
import importlib
import os


class StateEngine:
    def __init__(self, game_name: str = 'lixinsha', game_id: str = None, user_id: str = None):
        self.game_name = game_name
        self.engine = get_engine()
        self._init_scene()
        self.game_id = game_id
        if game_id is None:
            self.scene_name = 'start'
        else:
            self.recover_scene(game_id=game_id, user_id=user_id)
        
        

    def recover_scene(self, game_id: str = None, user_id: str = None):
        with Session(self.engine) as session:
            query = select(GameAction).where(
                GameAction.game_id == game_id,
                GameAction.user_id == user_id,
            ).order_by(GameAction.create_at.desc())
            action: GameAction = session.exec(query).first()
            if action is None:
                self.scene_name = 'start'
            else:
                action_state = action.state_id
                state_obj = {
                    '*': {
                        'state_id': action_state,
                    }
                }
                self.scene_name = action.node_name
                next_scene = self._get_next_scene(
                    state_obj=state_obj, user_id=user_id)
                self.scene_shim_wrapper(
                    scene=next_scene, role_name=action.role_name, user_id=user_id)
                self.scene_name = next_scene.node_name

    def _init_scene(self):
        self.scene_map: Dict[str, Scene] = {}
        scene_map = get_json_file('data/lixinsha-scene.json')
        for node_name in scene_map:
            scene = Scene(**scene_map[node_name])
            self.scene_map[node_name] = scene
            self.scene_map[node_name].node_name = node_name
            for msg in scene.msg:
                msg.node_type = scene.node_type
                msg.node_name = node_name

    def reload_scene_map(self, file: UploadFile = None, directory: str = 'data') -> str:
        try:
            self._init_scene()
            return f"game id为{self.game_id}的场景配置文件已重新加载"
        except Exception as e:
            return f"场景文件覆盖失败，错误如下: {str(e)}"

    @classmethod
    def overwritten_scene_map(cls, file: UploadFile = None, directory: str = 'data') -> str:
        if file is None:
            return "未上传文件"
        try:
            file_location = os.path.join(
                get_root_path(), directory, 'lixinsha-scene-original.json')
            with open(file_location, 'wb') as f:
                f.write(file.file.read())
            convert_px_to_rem(file_location)
            return "场景配置文件已重新覆盖"
        except Exception as e:
            return f"场景文件覆盖失败，错误如下: {str(e)}"

    def shim_wrapper(self, user_id: str = None, message: Message = None, player: Player = None):
        func = getattr(importlib.import_module(
            f'app.widget.{self.game_name}'), 'shim_wrapper')
        return func(game_id=self.game_id, user_id=user_id, message=message, state_engine=self, player=player)

    def scene_shim_wrapper(self, scene: Scene = None, role_name: str = None, user_id: str = None):
        func = getattr(importlib.import_module(
            f'app.widget.{self.game_name}'), 'scene_shim_wrapper')
        return func(scene=scene, game_id=self.game_id, role_name=role_name, user_id=user_id)

    def transition(self, user_id: str = '', action_state: int = None, action_role: str = None) -> Scene:
        if self.scene_name == 'end':
            return self.scene_name
        self._add_state(user_id=user_id,
                        action_state=action_state, action_role=action_role)
        state_obj = {
            '*': {
                'state_id': action_state,
            }
        }
        next_scene = self._get_next_scene(
            state_obj=state_obj, user_id=user_id)
        self.scene_shim_wrapper(
            scene=next_scene, role_name=action_role, user_id=user_id)
        self.scene_name = next_scene.node_name
        return next_scene

    def get_state_res(self, user_id: int = None, action_state: str = '') -> StateRes:
        state_obj = {
            '*': {
                'state_id': action_state,
            }
        }
        order = list(
            map(lambda x: x.role, self.scene_map[self.scene_name].msg))
        state_full = True
        state_res = StateRes(
            state_full=state_full,
            state_obj=state_obj,
            order=order,
            order_maintain=self.scene_map[self.scene_name].order_maintain
        )
        return state_res

    def _get_next_scene(self, state_obj: Dict = None, user_id: str = None):
        transition_map = self.scene_map[self.scene_name].transition
        if isinstance(transition_map, str):
            func = getattr(importlib.import_module(
                f'app.widget.{self.game_name}'), transition_map)
            node_name = func(scene_name=self.scene_name,
                             game_id=self.game_id, user_id=user_id)
            if node_name is None:
                node_name = self.scene_name
            return self._parse_dependency(node_name=node_name)
        else:
            state_str = '-'.join([str(state_obj[s]['state_id'])
                                 for s in state_obj])
            for node_name in transition_map:
                for state_code in transition_map[node_name]:
                    if state_code == '*' or state_code == state_str:
                        return self.scene_map[node_name]
                        # return self._parse_dependency(node_name=node_name)

    # 返回scene的配置，如果有依赖，根据依赖删除选项
    def _parse_dependency(self, node_name: str = None):
        scene = deepcopy(self.scene_map[node_name])
        for item in scene.msg:
            for choice in item.choices:
                if choice.depends_on is None:
                    continue
                for depend_scene_name in choice.depends_on:
                    # 查询Gameaction表中满足条件的记录
                    # TODO优化数据库查询，改成一次查询
                    depend = choice.depends_on[depend_scene_name]
                    with Session(self.engine) as session:
                        query = select(GameAction).where(
                            GameAction.game_id == self.game_id,
                            GameAction.node_name == node_name,
                            GameAction.role_name == depend['role'],
                            GameAction.state_id == depend['state']
                        )
                        action_list = session.exec(query).all()
                        if len(action_list) <= 0:
                            # 没有满足条件的记录，删除该选项
                            item.choices.remove(choice)
        return scene

    def _add_state(self, user_id: int = None, action_state: int = None, action_role: str = None):
        new_action = GameAction(
            game_id=self.game_id,
            user_id=user_id,
            node_name=self.scene_name,
            role_name=action_role,
            state_id=action_state
        )
        # 使用Session将新对象保存到数据库
        with Session(self.engine) as session:
            session.add(new_action)
            session.commit()
            session.refresh(new_action)

    def _get_name_by_state_id(self, state_id: str = None, role_name: str = None):
        scene = self.scene_map[self.scene_name]
        state_id_list = state_id.split(',')
        res_list = []
        for msg in scene.msg:
            if msg.role == role_name:
                for choice in msg.choices:
                    if str(choice.state) in state_id_list:
                        res_list.append(choice.btn)
        return ','.join(res_list)


if __name__ == '__main__':
    engine = StateEngine()
    # engine.transition(game_id=1, node_name='start',
    #                   action_state=1, action_role='girl')
