from openai import OpenAI

client = OpenAI(
    base_url="http://172.24.3.53:8000/v1",
    # base_url="http://localhost:8015/zjs-tag/v1",
    api_key="PbBv61yiGiZm6XRXrFRh"  # 未启用认证时可用任意字符串
)


def chat(prompt: str = '', system_prompt: str = ''):
    # 多轮对话
    chat_completion = client.chat.completions.create(
        model="qwen3-8b",
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {"role": "user", "content": prompt}
        ],
        extra_body={
            "chat_template_kwargs": {"enable_thinking": False},
        },
        timeout=120
    )
    response = chat_completion.choices[0].message.content
    # 去除思考过程 qwen3 xinference-v1.6.0.post1
    if "</think>" in response:
        response = response.split("</think>")[1].strip()
    elif "<think>" in response:
        response = response.split("<think>")[1].strip()
    return response


if __name__ == '__main__':
    print(chat(prompt = "hi how are you", system_prompt='xxx'))
