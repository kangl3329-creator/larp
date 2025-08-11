import pika
import json
import time
import re
from sqlmodel import Session, select
from itertools import combinations
from textwrap import dedent
from app.utils.tools import get_json_file
from app.interface.scene import Scene
from app.utils.llm import chat
from app.models.Comment import Comment
from app.utils.sql_op import get_engine
from app.utils.tools import get_config
app_config = get_config()


class CommentQueue:
    def __init__(self):
        self.init_mq()
        self.engine = get_engine()
        self.scene_map = get_json_file('data/lixinsha-scene.json')
        self.choice_reward_map = get_json_file(
            'data/lixinsha-choice-reward.json')
        self.system_prompt_imperfect = dedent("""
            我们正在做舆情处理的培训，给定突发舆情的场景，并给出一些问题和选项，用户选择了非最优的选项，请你结合最优选项以及该问题背后对应的规章条款，简要点评用户的选择，让用户了解最佳处理方式，注意，一定不要篡改对规章条款的解释，也不要编造条款依据
            舆情背景：2024年2月22日清晨，一艘货船撞击胜利桥桥墩。网络上各种猜测与质疑纷涌迅速扩散，舆情热度持续攀升！事态发展：事故导致桥面断裂，海上交通受阻，人员伤亡情况不明，事故尚未引发广泛关注，但需要迅速处置！
            回答尽量简洁，不要超过80字
            """)
        self.system_prompt_perfect = dedent("""
            我们正在做舆情处理的培训，给定突发舆情的场景，并给出一些问题和选项，用户选所选的是最优答案，请你结合最优选项以及该问题背后对应的规章条款，简要点评用户的选择，注意，一定不要篡改对规章条款的解释，也不要编造条款依据
            舆情背景：2024年2月22日清晨，一艘货船撞击胜利桥桥墩。网络上各种猜测与质疑纷涌迅速扩散，舆情热度持续攀升！事态发展：事故导致桥面断裂，海上交通受阻，
            人员伤亡情况不明，事故尚未引发广泛关注，但需要迅速处置！
            回答尽量简洁，不要超过80字
            """)
        self.system_prompt_no_choice = dedent("""
            我们正在做舆情处理的培训，给定突发舆情的场景，并给出一些问题和选项，用户没有选出答案，请你结合最优选项以及该问题背后对应的规章条款，简要点评正确答案，注意，一定不要篡改对规章条款的解释，也不要编造条款依据
            舆情背景：2024年2月22日清晨，一艘货船撞击胜利桥桥墩。网络上各种猜测与质疑纷涌迅速扩散，舆情热度持续攀升！事态发展：事故导致桥面断裂，海上交通受阻，
            人员伤亡情况不明，事故尚未引发广泛关注，但需要迅速处置！
            回答尽量简洁，不要超过80字
            """)
    
    def init_mq(self):
        self.config = app_config['mq']
        self.connection = self._create_connection()
        self.channel = self.connection.channel()

    def clear_mq(self):
        self.channel.queue_purge(queue=self.config["queue_name"])

    def _create_connection(self):
        credentials = pika.PlainCredentials(
            self.config["username"],
            self.config["password"]
        )
        parameters = pika.ConnectionParameters(
            host=self.config["host"],
            port=self.config["port"],
            virtual_host=self.config["virtual_host"],
            credentials=credentials
        )
        return pika.BlockingConnection(parameters)

    def _declare_queue(self):
        self.channel.queue_declare(
            queue=self.config["queue_name"],
            durable=True
        )

    def get_comment(self, node_name: str = '', user_choices_states: list = []):
        res = self.generate_comment_prompt(
            node_name=node_name, user_choices_states=user_choices_states)
        user_choices_states.sort()
        user_choices_states_str = ','.join([str(_item) for _item in user_choices_states])
        with Session(self.engine) as session:
            query = select(Comment).where(Comment.node_name == node_name).where(
                Comment.user_choices_states == user_choices_states_str)
            comment = session.exec(query).first()
            comment_obj = comment.dict(exclude={'id', 'active', 'create_at'})
            # session.delete(comment)
            # session.commit()
        comment_obj['best_choices'] = json.loads(comment.best_choices)
        comment_obj['user_choices'] = json.loads(comment.user_choices)
        return comment_obj

    def _callback(self, ch, method, properties, body):
        message = json.loads(body)
        if -1 in message['user_choices_states']:
            res = chat(system_prompt=self.system_prompt_no_choice, prompt=message['prompt'])
        elif set(message['best_choices']) == message['user_choices']:
            res = chat(system_prompt=self.system_prompt_perfect, prompt=message['prompt'])
        else:
            res = chat(system_prompt=self.system_prompt_imperfect, prompt=message['prompt'])
        with Session(self.engine) as session:
            user_choices_states = message['user_choices_states']
            user_choices_states.sort()
            user_choices_states = ','.join(
                [str(item) for item in user_choices_states])
            comment_res = Comment(
                node_name=message['node_name'],
                question=message['question'],
                comment=res.split('</think>')[1].strip(),
                user_choices_states=user_choices_states,
                user_choices=json.dumps(message['user_choices'], ensure_ascii=False),
                best_choices=json.dumps(message['best_choices'], ensure_ascii=False),
                reference=message['reference'],
                active=True
            )
            session.add(comment_res)
            session.commit()
        ch.basic_ack(delivery_tag=method.delivery_tag)

    def publish(self, message):
        try:
            self.channel.basic_publish(
                exchange=self.config["exchange"],
                routing_key=self.config["routing_key"],
                body=json.dumps(message),
                properties=pika.BasicProperties(
                    delivery_mode=2,  # 消息持久化[5](@ref)
                    content_type='application/json'
                )
            )
        except Exception as e:
            pass

    def start_consume(self):
        self.channel.basic_consume(
            queue=self.config["queue_name"],
            on_message_callback=self._callback,
            auto_ack=False
        )
        self.channel.start_consuming()

    def close(self):
        self.connection.close()

    def generate_comment_prompt(self, node_name: str = None, user_choices_states: list = []) -> bool:
        scene = Scene(**self.scene_map[node_name])
        if re.search(r'问题\d', node_name) is not None:
            question_str = scene.msg[0].texts[0]
        else:
            question_str = ''.join(list(filter(lambda item: re.search(r'问题：', item), scene.msg[0].texts)))
        best_choices = scene.msg[0].best_choices
        reference = scene.msg[0].reference
        if len(reference) > 0:
            reference = f'相关参考依据：{reference}'
        else:
            reference = '\n'
        user_choices = list(
            filter(lambda item: item.state in user_choices_states, scene.msg[0].choices))
        user_choices = [item.btn for item in user_choices]
        user_choice_str = '\n'.join(user_choices)
        best_choices = list(
            filter(lambda item: item.state in best_choices, scene.msg[0].choices))
        best_choices = [item.btn for item in best_choices]
        best_choice_str = '\n'.join(best_choices)
        
        
        if -1 in user_choices_states:
            prompt = dedent(f"""
            演练系统的问题：{question_str}
            正确答案应该是：{best_choice_str}
            {reference}
            用户没有选择答案，请结合相关信为用户讲解正确答案
            """)
        elif set(best_choices) != set(user_choices):
            prompt = dedent(f"""
            演练系统的问题：{question_str}
            我选择的答案为：{user_choice_str}
            更优答案应该是：{best_choice_str}
            {reference}
            请结合相关信息点评我的选择
            """)
        else:
            prompt = dedent(f"""
            演练系统的问题：{question_str}
            我选择的答案为：{user_choice_str}
            此答案与最优答案相同
            {reference}
            请结合相关信息点评我的选择
            """)

        self.publish(message={
            "node_name": node_name,
            "question": question_str,
            "user_choices_states": user_choices_states,
            "user_choices": user_choices,
            "best_choices": best_choices,
            "reference": reference,
            "prompt": prompt
        })
        return True

    def _imperfect_choices(self, best_choices: list = [], all_choices: list = [], mode: str = 'single'):
        res = []
        if mode == 'single':
            # 单选模式下，只需要将所有不是最佳选择的答案添加到结果中
            for choice in all_choices:
                # 排除最优答案
                # if choice not in best_choices:
                #     res.append([choice])
                res.append([choice])

        elif mode == 'multi':
            # 多选模式下，生成所有可能的组合
            for r in range(1, len(all_choices) + 1):  # 从1开始以避免空组合
                for combo in combinations(all_choices, r):
                    combo_list = list(combo)
                    # 排除完全匹配最佳答案的组合
                    # if set(combo_list) != set(best_choices):
                    #     res.append(combo_list)
                    res.append(combo_list)
        
        res.append([-1])
        return res

    def init_comment_queue(self):
        chapter_list = ['1章总结', '2章总结', '3章总结', '5章总结']
        self.clear_mq()
        for chapter in chapter_list:
            for node_name in self.choice_reward_map[chapter]:
                scene = Scene(**self.scene_map[node_name])
                user_choices_list = self._imperfect_choices(
                    best_choices=scene.msg[0].best_choices,
                    all_choices=[item.state for item in scene.msg[0].choices],
                    mode=scene.msg[0].choice_type
                )
                for user_choices_states in user_choices_list:
                    self.generate_comment_prompt(
                        node_name=node_name, user_choices_states=user_choices_states)


if __name__ == '__main__':
    q = CommentQueue()
    q.init_mq()
    q.init_comment_queue()
    q.start_consume()
