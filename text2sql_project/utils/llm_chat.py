from openai import OpenAI
import os
from database.engine import get_engine
import requests
from env.env_manager import eM


def test_connection(base_url, api_key):
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        # 有些平台有健康检查接口
        response = requests.get(
            f"{base_url}/models",
            headers=headers,
            timeout=10
        )
        print(f"连接成功！状态码: {response.status_code}")
        return True
    except requests.Timeout:
        print("连接超时：检查网络或base_url是否正确")
        return False
    except Exception as e:
        print(f"连接失败：{e}")
        return False

def call_llm(prompt: str, api_key, model, base_url=None) -> str:
    """
    调用大模型生成sql语句
    :param prompt: str 要求语句
    :param api_key: str 大模型api_key
    :param model:
    :param base_url: API 请求所指向的基础服务器地址, 默认为https://api.openai.com/v1
    :return:
    返回生成结果或者none
    """
    test_connection(base_url, api_key)
    client = OpenAI(
        api_key = api_key,
        base_url = base_url
    )
    try:
        print("开始生成")
        response = client.chat.completions.create(
            model=model,
            messages=[
                {'role':'user', 'content':prompt},
            ],
            stream=False,
            timeout=30
        )
        print("生成完成")
        print("大模型生成结果: ",response.choices[0].message.content[:200])
        return response.choices[0].message.content
    except Exception as e:
        print (f"调用LLM失败：{str(e)}")
        return None

def reinfer(query, response_text, api_key, model, base_url):
    """
    :param prompt: str 要求语句
    :param api_key: str 大模型api_key
    :param model:
    :param base_url: API 请求所指向的基础服务器地址, 默认为https://api.openai.com/v1
    :return:
    """
    test_connection(base_url, api_key)
    if response_text is None:
        print("操作完成")
        return "操作完成!"
    message = f"用户提问为：{query},数据库查找结果为：{str(response_text)},请你用平常对话的语句回答用户,并且严禁编造 增加 伪造任何于查找结果无关的内容或者数据"
    if eM.get('USE_DESKTOP') == 'True':
        message += ', 请用markdown语言输出'
    client = OpenAI(
        api_key=api_key,
        base_url=base_url
    )
    print(api_key)
    print(model)
    print(base_url)
    try:
        print("开始生成")
        print(f"message :{message}")
        response = client.chat.completions.create(
            model=model,
            messages=[{
                'role':'user',
                'content':message,
            }, ],
            stream=False,
            timeout=30
        )
        print("生成完成")
        print("大模型生成结果: ",response.choices[0].message.content[:200])
        return response.choices[0].message.content
    except Exception as e:
        print (f"调用LLM失败：{str(e)}")
        return None