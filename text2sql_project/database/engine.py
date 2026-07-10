from sqlalchemy import create_engine, text
import pymysql
import pandas as pd

"""
用法：
mysql_config: dict sql参数字典: host, user, password, database, charset 
get_engine(): 无参数，用mysql_config字典通过sqlalchemy进行数据库连接
read_table_to_dataframe(database, query): 
    query: str 仅限查找指令 SELECT 
    database: str 数据库名称
"""

# --- 配置部分 ---
mysql_config = {
    'host': 'localhost',  # 你的MySQL地址
    'user': 'root',  # 你的用户名
    'password': '123456',  # 你的密码
    'port': 3306,  # MySQL端口
    'database': 'kline_data',  # 目标数据库名，需要提前创建
    'charset': 'utf8mb4'  # 推荐使用utf8mb4以支持更多字符
}

dataset_engine = None

def set_config(_config: dict):
    for key, value in _config.items():
        if key in mysql_config:
            mysql_config[key] = value
        else:
            print(f"无用键值：{key}")

#
def get_engine():
    global dataset_engine
    if dataset_engine is None:
        url = f"mysql+pymysql://{mysql_config['user']}:{mysql_config['password']}@{mysql_config['host']}:{mysql_config['port']}/{mysql_config['database']}?charset={mysql_config['charset']}"
        dataset_engine = create_engine(url)
        return dataset_engine
    else:
        return dataset_engine

def read_table_to_dataframe(query):
    engine = get_engine()
    with engine.connect() as conn:
        try:
            df = pd.read_sql(query, conn)
            return df
        except Exception as e:
            print(e)
            conn.roll_back()
            return None

def running_result(response_text):
    if response_text is None:
        return None
    engine = get_engine()
    with engine.connect() as conn:
        try:
            result = conn.execute(text(response_text))
            if 'SELECT' in response_text:
                result = result.fetchall()
                return result
            else:
                conn.commit()
                return None
        except Exception as e:
            print(e)
            conn.rollback()
