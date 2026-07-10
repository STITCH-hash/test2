import chromadb
from openai import OpenAI
import os
import pandas as pd
import http, json
from env.env_manager import eM
"""
内嵌文字，将数据向量化存入chromadb中

用法:
vectorize(data_dict, illustration, api_key, model, path, name, base_url=None) :
search_data_dictory(query, api_key, model, path, name, n_results=5, base_url=None, filter_condition=None)
"""


def vectorize(data_dict, illustration, api_key, model, name, path=os.path.join('.', 'info', 'data_dictory_db'), base_url=None):
    '''
    向量化数据
    :param data_dict: list 数据字典中每个名词+解释
    :param illustration: list data_dict中单个元素的key值
    :param api_key: str 接入embedding模型的api_key
    :param model: str 仅限embedding模型
    :param path: str 向量数据库存储的位置
    :param name: str 向量数据库的名字
    :param base_url: str API 请求所指向的基础服务器地址, 默认为https://api.openai.com/v1
    :return:
    documents_to_embed: list 数据原文本
    embeddings: list 数据内嵌后的向量
    '''
    client = OpenAI(api_key = api_key, base_url=base_url)
    documents_to_embed = []
    for row in data_dict:
        text = str()
        for item in illustration:
            text += f"{item}: {row[item]}, "
        documents_to_embed.append(text)
    size = len(documents_to_embed)
    times = size // 8
    embeddings = []
    print("开始进行批量向量化")
    for i in range(times):
        response = client.embeddings.create(
            model=model,
            input=documents_to_embed[i * 8: (i + 1) * 8]
        )
        embeddings += [embed.embedding for embed in response.data]
    if times * 8 < size - 1:
        response = client.embeddings.create(
            model=model,
            input=documents_to_embed[times * 8:]
        )
        embeddings += [embed.embedding for embed in response.data]
    print('向量化结束')
    print("向量化的特征个数：", len(embeddings))

    client_chroma = chromadb.PersistentClient(path=path)
    collection = client_chroma.get_or_create_collection(name=name)
    ids = [f"item_{idx}" for idx in range(len(embeddings))]

    collection.add(
        documents=documents_to_embed,
        embeddings=embeddings,
        ids=ids,
    )
    return documents_to_embed, embeddings

def search_data_dictory(query, api_key, model, path, name, n_results=5, base_url=None, filter_condition=None):
    """
    输入询问语句，找出相关联的数据
    :param query: str 询问语句
    :param api_key: str 接入embedding模型的api_key
    :param model: str 仅限embedding模型
    :param path: str 向量数据库存储的位置
    :param name: str 向量数据库的名字
    :param n_results: int 提取出前n个与语句相关度最高的数据字典数据
    :param base_url: str API 请求所指向的基础服务器地址, 默认为https://api.openai.com/v1
    :param filter_condition:
    :return:
    """
    client = OpenAI(api_key=api_key, base_url=base_url)
    response = client.embeddings.create(
        model=model,
        input=[query]
    )

    query_embedding = response.data[0].embedding

    client_chroma = chromadb.PersistentClient(path=path)
    collection = client_chroma.get_collection(name=name)

    if filter_condition:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_condition,  # 添加元数据过滤
            include=["documents", "distances"]
        )
    else:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            include=["documents", "distances"]
        )
    return results

#测试函数
def format_search_results(results):
    print("=" * 80)
    print(f"找到 {len(results['ids'][0])} 个相关字段：\n")

    for idx in range(len(results['ids'][0])):
        print(f"【结果 {idx + 1}】")
        print(f"  ID: {results['ids'][0][idx]}")
        print(f"  文档内容: {results['documents'][0][idx]}")
        print(f"  相似度距离: {results['distances'][0][idx]:.4f}")

        # 如果有元数据则显示
        if results['metadatas'] and results['metadatas'][0]:
            print(f"  元数据: {results['metadatas'][0][idx]}")
        print("-" * 80)


