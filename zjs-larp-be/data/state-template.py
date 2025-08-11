{
    "choice_node": {  # 大的逻辑是把不同角色接收的信息分开，服务器仅控制下发msg，接收到msg后，展示逻辑前端组件化，状态转移逻辑与reward逻辑后端完成
        "node_name": {
            # 背景介绍类可以与选择类节点统一，背景类节点没有choices，支持扩展类型：background_node, choice_node, summary_node
            "type": "choice_node",
            # 为了方便扩展算分模型，将分数体系从状态转移的配置中抽走，在代码中实现奖励，代码片段是一系列灵活的脚本，对不同选项的属性配置在脚本中完成，如需json配置，可在与对应脚本配套使用
            "reward_type": "lxs_r1",
            "operation_order": True,  # 彼此间是否有选择顺序，如果有顺序，则按照下述的数组顺序进行，只有依赖角色选毕，后续角色的提交按钮才能提交
            "msg": [
                {
                    "role": "role1_name",
                    "text": [
                        "背景资料"
                    ],
                    "imgs": [
                        "https://s.coze.cn/t/Cv6iriasST2_46A6/"
                    ],
                    "choice_type": "single",  # single/multi
                    "choices": [
                        {
                            "btn": "选项1",
                            "state": 0
                        },
                        {
                            "btn": "选项2",
                            "state": 1
                        }
                    ]
                },
                {
                    "role": "role2_name",
                    "text": [
                        "给role2的背景资料"
                    ],
                    "img": "https://s.coze.cn/t/CqYP-nFiQsMex4sO/",

                    "choice_groups": [
                        {
                            "group": "xxx",
                            "choice_type": "single",  # single/multi
                            "choices": [
                                {
                                    "btn": "这是一个依赖性按钮，依赖于其他场景的选择（即数据库中的存在与否）的状态",
                                    "state": 0,
                                    "depends_on": {
                                        "start": {
                                            "role": "rolexxx_name",
                                            "state": 0,
                                            "show": False
                                        }
                                    }
                                },
                                {
                                    "btn": "其他选项",
                                    "state": 1
                                }
                            ]
                        },
                        {
                            "group": "xxx",
                            "choice_type": "single",  # single/multi
                            "choices": [
                                {
                                    "btn": "xxx",
                                    "state": 0,
                                },
                                {
                                    "btn": "其他选项",
                                    "state": 1
                                }
                            ]
                        }
                    ]
                }
            ],
            "transition": {
                "next_scene_1": [
                    "1-*",  # 按配置文件中前述字段配置
                    "*-1"
                ],
                "next_scene_2": [
                    "0-0"
                ]
            }
        }
    },
    "summary_node": {}
}
