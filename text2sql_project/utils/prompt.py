import pandas as pd
from database.engine import read_table_to_dataframe
from database.vector_database import search_data_dictory
import utils.llm_chat as llm
from env.env_manager import eM
import os
from collections import deque

class SlidingWin:
    def __init__(self, maxsize):
        self.maxsize = maxsize
        self.window = deque(maxlen=maxsize)

    def append(self, query):
        self.window.append(query)

    def to_list(self):
        return list(self.window)

    def size(self):
        return len(self.window)

    def __getitem__(self, idx):
        return self.window[idx]

sW = SlidingWin(10)
def create_prompt(query, api_key,
                  model="text-embedding-v4", n_results=5, base_url=None,
                  filter_condition=None, path=os.path.join(".", 'info', 'data_dictory_db'),
                  name='data_dictory'):
    tables =  ['kline', 'symbols_pool']
    schema_text = f"【数据库结构】\n"
    for table in tables:
        schema_text += f"表名：{table}\n"
        df = read_table_to_dataframe(f"SHOW FULL COLUMNS FROM {table}")
        for row in range(df.shape[0]):
            schema_text += f"- {df.iloc[row, 0]} : {df.iloc[row, 8]}\n"
        schema_text += "\n"
    schema_text += f"【业务概念】\n"
    print('查找开始')
    result = search_data_dictory(query, api_key=api_key, path=path, n_results=n_results, base_url=base_url, filter_condition=filter_condition, model=model, name=name)
    print('查找完成')
    vals = result['documents'][0]
    for val in vals:
        schema_text += f"- {val}\n"

    size = sW.size()
    if size != 0:
        schema_text += "\n【用户以前询问过的问题】 注：序号越小时间越近\n"
    for i in range(size - 1, -1, -1):
        schema_text += f"{size - i}.{sW[i]}\n"

    schema_text += f"\n【用户问题】\n{query}\n\n"
    my_database = eM.get('DATABASE')
    schema_text += f'''【输出硬要求】\n 
        1. 只输出SQL可执行语句，及模型输出无需任何处理即可执行，不要有任何解释、注释或多余文字 
        2. 如果问题需要多表关联，请使用JOIN 
        3. 如果无法根据提供的信息生成SQL，请直接输出"无法生成"
        4. 输出SQL语句必须兼容 {my_database} 数据库
        5. 无需在任何地方标注这是sql的语句，例如：在开头第一行或者结尾最后一行写"sql:"
        '''
    sW.append(query)
    return schema_text


if __name__ == '__main__':
    eM.reset(os.path.join("..", 'info', 'env_file.env'))
    api = eM.get('VEC_API_KEY')
    base_url = eM.get('VEC_BASE_URL')
    model = eM.get('VEC_MODEL')
    print(api, base_url, model)
    create_prompt("昨日股票代码为600191的交易额",
                  api, model, n_results=5, base_url=base_url, filter_condition=None, path=os.path.join("..", 'info', 'data_dictory_db'))
    result = create_prompt("昨日它的交易额",
                           api, model, n_results=5, base_url=base_url, filter_condition=None,
                           path=os.path.join("..", 'info', 'data_dictory_db'))

    print(result)