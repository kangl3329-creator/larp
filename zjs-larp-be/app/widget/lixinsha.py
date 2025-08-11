import pandas as pd
import copy
import json
import re
from sqlmodel import Session, select, func, update
from starlette.types import Message
from collections import Counter
from app.models.GameAction import GameAction
from app.models.GameScore import GameScore
from app.utils.sql_op import get_engine
from app.utils.tools import get_json_file
from app.utils.multidimension_table_robot import MultidimensionTable
from app.service.state_engine import StateEngine
from app.service.npc import npc_state
from app.interface.player import Player
from app.interface.scene import Scene
from app.service.comment_queue import CommentQueue
import logging

engine = get_engine()
choice_reward_map = get_json_file('data/lixinsha-choice-reward.json')
scene_map = get_json_file('data/lixinsha-scene.json')
chapter_map = get_json_file('data/lixinsha-chapter.json')


def reload_scene_map():
    global scene_map
    scene_map = get_json_file('data/lixinsha-scene.json')


def chapter_transfer(scene_name: str = None, game_id: str = None, user_id: str = None) -> str:
    chapter_map = {
        '0': '1章背景',
        '1': '2章背景',
        '2': '3章背景',
        '3': '4章背景',
        '4': '5章背景'
    }
    chapter_map_reversed = {
        '演练流程': '-1',
        '1章总结': '0',
        '2章总结': '1',
        '3章总结': '2',
        '4章总结': '3',
        '5章总结': '4'
    }
    with Session(engine) as session:
        query = select(GameAction).where(
            GameAction.game_id == game_id,
            GameAction.node_name == '演练流程',
            GameAction.user_id == user_id,
        ).order_by(GameAction.create_at.desc())
        res = session.exec(query).first()
        if res is None:
            return None
        action_list = res.state_id.split(',')
    rest_chapter_list = list(
        filter(lambda x: x > chapter_map_reversed[scene_name], action_list))

    # 结束，要么返回演练流程，要么游戏结束跳转开头
    if len(rest_chapter_list) == 0:
        res = completed_chapters(game_id=game_id, user_id=user_id)
        res = list(filter(lambda x: x['completed'], res))
        if len(res) >= 5:
            return '6章总结'
        return '尚未完成'

    key = min(rest_chapter_list)
    return chapter_map[str(int(key))]


def inactive_action(game_id: str = None):
    with Session(engine) as session:
        stmt = update(GameAction).where(
            GameAction.game_id == game_id, GameAction.active.is_(True)).values(active=False)
        session.exec(stmt)
        session.commit()


def shim_wrapper(game_id: str = None, user_id: str = None, message: Message = None, state_engine: StateEngine = None, player: Player = None):
    if state_engine.scene_name == '角色选择':
        role_map = {
            0: "red_side",
            1: "blue_side",
            2: "neutral_side",
        }
        role_name = role_map[int(message.get('action_state'))]
        player.role_name = role_name
        npc_state(game_id=game_id, user_role=role_name)
    elif state_engine.scene_name == '4章总结':
        role_name = 'gov_staff'
        player.role_name = role_name


# 不会写数据库，请注意后续维持不要改写数据库
def scene_shim_wrapper(scene: Scene = None, game_id: str = None, role_name: str = None, user_id: str = None):
    for item in scene.msg:
        item.node_type = scene.node_type
        if scene.node_type == 'choice_node':
            chapter_whitelist = [
                '（一）突发事故：信息上报与应急响应',
                '（二）舆情初现：权威发布与舆论引导',
                '（三）舆情发酵：信息更新与舆论监控'
            ]
            if len(scene.msg) > 0 and scene.msg[0].chapter in chapter_whitelist:
                item.attachment.update({
                    'type': 'choose_progress',
                    'progress': choose_progress(scene=scene, role_name=role_name)
                })

        if scene.node_name in ['演练流程', '尚未完成']:
            item.attachment.update({
                'completed_chapters': completed_chapters(game_id=game_id, user_id=user_id)
            })

        if scene.node_name in ['1章总结', '2章总结', '3章总结', '4章总结', '5章总结', '6章总结']:
            score = 0
            if scene.node_name == '6章总结':
                score_dict = cal_score(
                    game_id=game_id, chapter_list=['1章总结', '2章总结', '3章总结', '4章总结', '5章总结'], user_id=user_id)
                for node_name, _score in score_dict.items():
                    score += _score / len(score_dict)
            else:
                score_dict = cal_score(
                    game_id=game_id, chapter_list=[scene.node_name], user_id=user_id)
                score = score_dict.get(scene.node_name, -1)
            item.attachment.update({
                'type': 'choice_reward',
                'reward': score
            })
            # 非最优答案解析
            if scene.node_name not in ['4章总结', '6章总结']:
                item.attachment.update({
                    'comment_obj': get_imperfect_comment(game_id=game_id, scene=scene, user_id=user_id)
                })
        elif scene.node_type == 'reward_node':
            item.attachment.update({
                'type': '4chapter_reward',
                'reward': cal_score_4chapter(game_id=game_id, node_name=scene.node_name, player_role=role_name)
            })

        pattern = re.compile(r'场景\d+节点\d+')
        if pattern.match(scene.node_name):
            item.attachment.update({
                'type': 'chosen_policy',
                'policy': get_chosen_policy(game_id=game_id, node_name=scene.node_name)
            })

def completed_chapters(game_id: str = None, user_id: str = None, role_name: str = None):
    # 判断本次游戏是否完成全部章节
    with Session(engine) as session:
        query = select(func.group_concat(GameAction.state_id, ',').label('state_id')).where(
            GameAction.node_name == '演练流程',
            GameAction.user_id == user_id,
            GameAction.game_id == game_id
        )
        completed_res = session.exec(query).first()
        completed_list = []
        if completed_res is None:
            completed_list = []
        else:
            completed_list = list(
                set(filter(lambda x: x != '', completed_res.split(','))))
        completed_list = [int(x) for x in completed_list]
        result = copy.deepcopy(chapter_map)
        chapter_list = ['1章总结', '2章总结', '3章总结', '4章总结', '5章总结']
        score_map = cal_score(
            game_id=game_id, chapter_list=chapter_list, user_id=user_id)
        for item in result:
            item['score'] = score_map[item['chapter']]
            if item['id'] in completed_list:
                item['completed'] = True
            else:
                item['completed'] = False
        return result


def choose_progress(scene: Scene = None, role_name: str = None):
    count = 0
    order = 0
    res = ''
    for scene_name in scene_map:
        _scene = Scene(**scene_map[scene_name])
        msg_list = _scene.msg
        for msg in msg_list:
            if msg.role == role_name and msg.chapter == scene.msg[0].chapter and _scene.node_type == 'choice_node':
                count += 1
            if scene_name == scene.node_name:
                order = count
                if msg.choice_type == 'single':
                    res = '单选题：'
                elif msg.choice_type == 'multi':
                    res = '多选题：'
    res += f'{order}/{count}'
    return res


def cal_score(game_id: str = None, chapter_list: list = [], user_id: str = None) -> dict:
    action_map = {}
    score_map = {}
    with Session(engine) as session:
        query = select(GameAction).where(
            GameAction.game_id == game_id,
            GameAction.user_id == user_id,
            GameAction.state_id.not_in(['*', '-'])
        )
        res = session.exec(query).all()
        for item in res:
            action_map[item.node_name] = item
    for chapter in chapter_list:
        if chapter != '4章总结':
            question_num = len(choice_reward_map[chapter])
            answer_map = choice_reward_map[chapter]
            score_map[chapter] = 0
            for node, correct_answers in answer_map.items():
                if action_map.get(node, None) is None or action_map[node].state_id == '-':
                    continue
                user_answers = [int(_item)
                                for _item in action_map[node].state_id.split(',')]
                score_map[chapter] += len(set(correct_answers)
                                          & set(user_answers)) / len(correct_answers)
            score_map[chapter] = round(
                score_map[chapter] / question_num * 100)
        else:
            role_name = None
            for node_name, action in action_map.items():
                if action.role_name != 'gov_staff':
                    role_name = action.role_name
                    break
            if role_name is not None:
                score_map[chapter] = cal_score_4chapter(
                    game_id=game_id, mode='role', player_role=role_name).get(role_name, 0)
            else:
                score_map[chapter] = 0
    return score_map


def cal_score_4chapter_single_node(node_name: str = '', player_role: str = '', chosen_state_map: dict = {}) -> dict:
    role_list = ['red_side', 'blue_side', 'neutral_side']
    red_score_map = {
        'A': 2,
        'B1': 1,  # B1遇到A变成2分
        'B2': 1,
        'C': 3,
        'D': 0.5
    }
    blue_score_map = {
        'A': 2,
        'B1': 1,  # B1遇到A变成2分
        'B2': 1,
        'C': 3,
        'D': 0.5
    }
    neutral_score_map = {
        'A': {
            'red_side': -1,
            'blue_side': 0.5,
            'neutral_side': 1
        },  # 攻方 守方 中立方 -1 0.5 1 支持守方
        'B': {
            'red_side': 0.5,
            'blue_side': -1,
            'neutral_side': 1
        },  # 攻方 守方 中立方 0.5 -1 1 支持攻方
        'C': {
            'red_side': 0,
            'blue_side': 0,
            'neutral_side': 2
        }  # 攻方 守方 中立方 0 0 2 支持中立方
    }
    scale_map = [
        [2.2, 1.3, 3],
        [1.3, 2.2, 3],
        [1.3, 1.3, 4.1]
    ]
    score_map = {
        'red_side': 0,
        'blue_side': 0,
        'neutral_side': 0
    }
    if chosen_state_map.get(player_role) == '-':  # 使用 .get() 同样更安全
        return score_map

    for role in role_list:
        answers = choice_reward_map[f'4章总结_{role}'][node_name]
        user_answers = [answers[int(_item)] for _item in chosen_state_map.get(role, '0').split(',')]
        for answer in user_answers:
            # --- 修复在这里 ---
            if role == 'neutral_side':
                # 就地修改字典，而不是替换整个字典
                scores_to_add = neutral_score_map[answer]
                score_map['red_side'] += scores_to_add.get('red_side', 0)
                score_map['blue_side'] += scores_to_add.get('blue_side', 0)
                score_map['neutral_side'] += scores_to_add.get('neutral_side', 0)
            # --- 修复结束 ---
            elif role == 'red_side':
                score_map['red_side'] += red_score_map[answer]
                if answer == 'B1' and 'A' in user_answers:
                    score_map['red_side'] += 1
            elif role == 'blue_side':
                score_map['blue_side'] += blue_score_map[answer]
                if answer == 'B1' and 'A' in user_answers:
                    score_map['blue_side'] += 1

    scale_index = role_list.index(player_role)
    # 错误发生在这里，因为经过循环后，score_map可能缺少了某个键
    score_map = {
        'red_side': round(score_map['red_side'] * scale_map[scale_index][0]),
        'blue_side': round(score_map['blue_side'] * scale_map[scale_index][1]),
        'neutral_side': round(score_map['neutral_side'] * scale_map[scale_index][2])
    }
    return score_map


def cal_score_4chapter(game_id: str = None, node_name: str = '场景4节点3', mode: str = 'dimension', player_role='') -> int:
    role_list = ['red_side', 'blue_side', 'neutral_side']
    score_map = {
        'red_side': 0,
        'blue_side': 0,
        'neutral_side': 0
    }
    state_map = {}
    with Session(engine) as session:
        query = select(GameAction).where(
            GameAction.game_id == game_id,
            GameAction.node_name < node_name,
            GameAction.state_id.not_in(['*', '-']),
            GameAction.role_name.in_(role_list)
        )
        res = session.exec(query).all()
        for item in res:
            if state_map.get(item.node_name) is None:
                state_map[item.node_name] = {}
            state_map[item.node_name][item.role_name] = item.state_id

    
    for node, role_state_map in state_map.items():
        score_map = dict(Counter(score_map) +
                                    Counter(cal_score_4chapter_single_node(node_name=node, player_role=player_role, chosen_state_map = role_state_map)))
    score_map = {
        'red_side': round(score_map['red_side']),
        'blue_side': round(score_map['blue_side']),
        'neutral_side': round(score_map['neutral_side'])
    }

    if mode == 'dimension':
        score_map = {
            '舆情影响力': score_map['red_side'],
            '政府公信力': score_map['blue_side'],
            '社会关切度': score_map['neutral_side']
        }
    return score_map


def count_score():
    with Session(engine) as session:
        query = select(GameAction).where(
            GameAction.state_id.not_in(['*']),
            GameAction.id.not_in(select(GameScore.action_id)),
            GameAction.node_name.not_in(['演练流程', '角色选择'])
        )
        results = session.exec(query).all()
        state_map = {}
        action_map = {}
        for _item in results:
            if state_map.get(_item.node_name) is None:
                state_map[f'{_item.game_id}/{_item.node_name}'] = {}
            state_map[f'{_item.game_id}/{_item.node_name}'][_item.role_name] = _item.state_id
            if 'npc' not in _item.user_id:
                action_map[f'{_item.game_id}/{_item.node_name}'] = _item
        for key, item in action_map.items():
            game_id, node_name = key.split('/')
            correct_answer = get_correct_answer(
                node_name=node_name, role_name=item.role_name, chosen_state_map=state_map[key])

            game_score = GameScore(
                action_id=item.id,
                game_id=item.game_id,
                user_id=item.user_id,
                node_name=item.node_name,
                chapter=correct_answer['chapter'],
                role_name=item.role_name,
                state_id=','.join(sorted(item.state_id.split(','))),
                correct_state_id=','.join(correct_answer['correct_state_id']),
                user_choices=','.join(correct_answer['user_choices']),
                best_choices=','.join(correct_answer['best_choices']),
                score=correct_answer['score'],
            )
            session.add(game_score)
            session.commit()


def get_correct_answer(node_name: str = None, role_name: str = None, chosen_state_map: dict = {}):
    res = {
        'correct_state_id': [],
        'user_choices': [],
        'best_choices': [],
        'score': 0,
        'chapter': ''
    }
    if role_name == 'gov_staff':
        found = False
        for chapter, answer_map in choice_reward_map.items():
            for _node_name, answers in answer_map.items():
                if _node_name == node_name:
                    res['correct_state_id'] = [str(item) for item in answers]
                    res['score'] = len(set(res['correct_state_id']) & set(chosen_state_map['gov_staff'].split(
                        ','))) / len(res['correct_state_id']) * 100 / len(answer_map.keys())
                    res['chapter'] = chapter.replace('总结', '')
                    found = True
                    break
            if found:
                break
    else:
        res['chapter'] = '4章'
        if role_name == 'neutral_side':
            res['correct_state_id'] = ['0']
        else:
            res['correct_state_id'] = ['0', '1']
        res['score'] = cal_score_4chapter_single_node(
            node_name=node_name, player_role=role_name, chosen_state_map=chosen_state_map).get(role_name, 0)
    res['score'] = round(res['score'])
    scene = Scene(**scene_map[node_name])
    chosen_state_id = chosen_state_map.get(role_name, '').split(',')
    for msg in scene.msg:
        if msg.role == role_name or msg.role == '*':
            for choice in msg.choices:
                if str(choice.state) in res['correct_state_id']:
                    res['best_choices'].append(choice.btn)
                if str(choice.state) in chosen_state_id:
                    res['user_choices'].append(choice.btn)

    # 确保 user_choices 是字符串列表
    if isinstance(res['user_choices'], str):
        res['user_choices'] = res['user_choices'].split(',')
    elif not isinstance(res['user_choices'], list):
        res['user_choices'] = [str(res['user_choices'])]

    res['user_choices'] = [str(item) for item in res['user_choices']]

    for key in res:
        if isinstance(res[key], list):
            res[key] = sorted(res[key])
    return res

def score2multitable():
    table = MultidimensionTable()
    table_name = 'larp'
    table_id = 'table_id_score'
    exist_records = table.retrieve(table_name=table_name, table_id=table_id, total_num=10000)

    # --- FIX IS HERE ---
    if exist_records.shape[0] == 0:
        exist_record_ids = []
    else:
        # 清理从多维表格中取出的数据，确保没有 NaN
        clean_action_ids = exist_records['action_id'].dropna().astype(int)
        exist_record_ids = clean_action_ids.tolist()
    # --- END OF FIX ---
    logging.info(f"exist_records shape: {exist_records.shape}")

    with Session(engine) as session:
        # 现在 exist_record_ids 是干净的，这个查询不会再报错
        query = select(GameScore).where(
            GameScore.action_id.not_in(exist_record_ids)
        )
        results = session.exec(query).all()

        # 你这里处理从数据库读取数据中的 NaN 的逻辑是正确的，予以保留
        res = []
        for item in results:
            item_dict = item.model_dump()
            logging.info(f"results item_dict : {item_dict}")
            for key, value in item_dict.items():
                if isinstance(value, float) and pd.isna(value):
                    item_dict[key] = None
            res.append(item_dict)

        res_df = pd.DataFrame(data=res)
        if res_df.shape[0] == 0:
            return

        logging.info(f"DataFrame columns before processing: {res_df.columns.tolist()}")
        if 'user_id' in res_df.columns:
            res_df['user_id'] = res_df['user_id'].astype(str)

        # 新的正确代码:
        if 'best_choices' in res_df.columns:
            # 如果x是字符串，就按逗号分割；否则（比如None或NaN），返回空列表
            res_df['best_choices'] = res_df['best_choices'].apply(
                lambda x: x.split(',') if isinstance(x, str) and x else []
            )
        # --- 修改结束 ---

        # 将干净的 DataFrame 插入表格
        insert_result = table.insert_data2table(res_df, table_name=table_name, table_id=table_id)
        logging.info(f"Number of results: {len(results)}")
        logging.info(f"res_df shape: {res_df.shape if 'res_df' in locals() else 'res_df not defined'}")
        logging.info(f"insert_result: {insert_result}")
        print(insert_result)
        

def test_score_4chapter(player_role: str = 'red_side'):
    import random
    score_map = {
        'red_side': 0,
        'blue_side': 0,
        'neutral_side': 0
    }
    red_score_map = {
        'A': 2,
        'B1': 1,  # B1遇到A变成2分
        'B2': 1,
        'C': 3,
        'D': 0.5
    }
    blue_score_map = {
        'A': 2,
        'B1': 1,  # B1遇到A变成2分
        'B2': 1,
        'C': 3,
        'D': 0.5
    }
    scale_map = [
        [2.2, 1.3, 3],
        [1.3, 2.2, 3],
        [1.3, 1.3, 4.1]
    ]
    neutral_score_map = {
        'A': {
            'red_side': -1,
            'blue_side': 0.5,
            'neutral_side': 1
        },  # 攻方 守方 中立方 -1 0.5 1
        'B': {
            'red_side': 0.5,
            'blue_side': -1,
            'neutral_side': 1
        },  # 攻方 守方 中立方 0.5 -1 1
        'C': {
            'red_side': 0,
            'blue_side': 0,
            'neutral_side': 2
        }  # 攻方 守方 中立方 0 0 2
    }
    role_list = ['red_side', 'blue_side', 'neutral_side']
    for role in role_list:
        answer_map = choice_reward_map[f'4章总结_{role}']
        for node, answers in answer_map.items():
            if role != player_role:
                if role == 'neutral_side':
                    user_answers = [
                        answers[int(_item)] for _item in [2]]
                else:
                    user_answers = [
                        answers[int(_item)] for _item in [0, 1]]
            else:
                if role == 'neutral_side':
                    user_answers = [
                        answers[int(_item)] for _item in [random.randint(0, 2)]]
                else:
                    all_combinations = [[i] for i in range(4)]  # 单数组合
                    for i in range(4):
                        for j in range(i + 1, 4):
                            all_combinations.append([i, j])  # 两数组合
                    random_choice = random.choice(all_combinations)
                    user_answers = [
                        answers[int(_item)] for _item in random_choice]
            for answer in user_answers:
                if role == 'neutral_side':
                    score_map = dict(Counter(score_map) +
                                     Counter(neutral_score_map[answer]))
                elif role == 'red_side':
                    score_map['red_side'] += red_score_map[answer]
                    if answer == 'B1' and 'A' in user_answers:
                        score_map['red_side'] += 1
                elif role == 'blue_side':
                    score_map['blue_side'] += blue_score_map[answer]
                    if answer == 'B1' and 'A' in user_answers:
                        score_map['blue_side'] += 1
    scale_index = role_list.index(player_role)
    score_map = {
        'red_side': round(score_map['red_side'] * scale_map[scale_index][0]),
        'blue_side': round(score_map['blue_side'] * scale_map[scale_index][1]),
        'neutral_side': round(score_map['neutral_side'] * scale_map[scale_index][2])
    }
    return score_map


def get_imperfect_comment(game_id: str = None, scene: Scene = None, user_id: str = None):
    node_name_list = choice_reward_map[scene.node_name].keys()
    result = []
    with Session(engine) as session:
        query = select(GameAction).where(
            GameAction.game_id == game_id,
            GameAction.node_name.in_(node_name_list),
            GameAction.user_id == user_id,
            GameAction.state_id.not_in(['*'])
        )
        cq = CommentQueue()
        action_list = session.exec(query).all()
        for item in action_list:
            item.state_id = item.state_id.replace('-', '-1')
            user_choices_states = [int(_item)
                                   for _item in item.state_id.split(',')]
            comment_obj = cq.get_comment(
                node_name=item.node_name, user_choices_states=user_choices_states)
            if comment_obj is None:
                continue
            result.append(comment_obj)
    return result


def get_chosen_policy(game_id: str = None, node_name: str = None):
    node_name = node_name.replace('小结', '')
    chosen_policy = {}
    chosen_card = {}
    with Session(engine) as session:
        query = select(GameAction).where(
            GameAction.game_id == game_id,
            GameAction.node_name == node_name,
            GameAction.state_id.not_in(['*', '-'])
        )
        res = session.exec(query)

        msg_list = scene_map[node_name]['msg']
        policy_map = {}
        card_map = {}
        for msg in msg_list:
            for choice in msg['choices']:
                card_name = choice['btn'].split('【')[1].split('】')[0]
                policy_map[f'{msg["role"]}-{choice["state"]}'] = choice['btn'].split('】：')[
                    1]
                card_map[f'{msg["role"]}-{choice["state"]}'] = card_name

        for item in res:
            for state_id in item.state_id.split(','):
                if item.role_name not in chosen_policy:
                    chosen_policy[item.role_name] = [
                        policy_map[f'{item.role_name}-{state_id}']]
                    chosen_card[item.role_name] = [
                        card_map[f'{item.role_name}-{state_id}']]
                else:
                    chosen_policy[item.role_name].append(
                        policy_map[f'{item.role_name}-{state_id}'])
                    chosen_card[item.role_name].append(
                        card_map[f'{item.role_name}-{state_id}'])
        goal_map = {
            'red_side': '',
            'blue_side': '',
            'neutral_side': ''
        }
        goals = json.loads(scene_map[node_name + '小结']['msg'][0]['texts'][0])
        for key in goal_map:
            chosen_policy[key] = {
                'choices': [_ for _ in chosen_policy.get(key, ['未选择'])],
                'goal': goals[key.replace('_side', '_goal')],
                'cards': [_ for _ in chosen_card.get(key, ['未选择'])]
            }
        return chosen_policy


def test():
    import pandas as pd
    for role in ['red_side', 'blue_side', 'neutral_side']:
        max_score = 0
        min_score = 1000
        data = []
        count_victory = 0
        for i in range(10000):
            res = test_score_4chapter(player_role=role)
            data.append({
                'red_side': res['red_side'],
                'blue_side': res['blue_side'],
                'neutral_side': res['neutral_side']
            })
            if res.get(role) >= max(res.values()):
                count_victory += 1
        print(role, count_victory, 10000)
        df = pd.DataFrame(data)
        print(df.describe())


if __name__ == '__main__':
    test()
    # res = cal_score_4chapter(game_id='62568ba2-0e23-11f0-ab2c-acde48001122', player_role='blue_side', mode='', node_name='场景1节点1')
    # print(res)
    # count_score()
    # score2multitable()
