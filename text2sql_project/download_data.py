import pandas
import pandas as pd
import time
from database.engine import get_engine, read_table_to_dataframe
from sqlalchemy import create_engine, inspect
from tickflow import TickFlow
import error.exceptions as ex
from database.engine import mysql_config
import pymysql
import akshare

"""
用于下载数据
"""

def fetch_and_store(tf):
    """
    :param nowadays: str of the data : years+months+days
    :return:
    """
    table_names = ['kline', 'symbols_pool']
    del_columns = ['region','last_price','prev_close','ext.type','ext.name','ext.change_pct','ext.change_amount','ext.amplitude','ext.turnover_rate']
    kline_list = []
    symbols = []
    names = []
    engine = get_engine()
    print("开始获取实时行情数据》》》")
    now_df = tf.quotes.get(universes=["CN_Equity_A"], as_dataframe=True)
    print("实时行情数据获取成功。")

    symbol_pool = now_df["symbol"]
    symbol_pool = symbol_pool.to_list()
    print("开始获取历史k线数据")
    his_data = tf.klines.batch(symbol_pool, period="1d", as_dataframe=True, count=30)
    print("历史K线数据获取成功")
    for key, df in his_data.items():
        df['symbol'] = df['symbol'].str.split('.', expand=True)[0]
        kline_list.append(df)
        symbols.append(key.split('.')[0])
        names.append(df['name'][0])

    kline_df = pd.concat(kline_list, ignore_index=True, axis=0)
    symbol_pool = pd.DataFrame({
        'symbol': symbols,
        'name': names,
    })
    symbol_pool.to_sql(name=table_names[1], con=engine, if_exists='replace', index=False)
    kline_df.to_sql(name=table_names[0], con=engine, if_exists='replace', index=False)

def modify(symbols_pool, modify_column_text, modify_column_text_sym, modify_table_text=None, modify_table_text_sym=None):
    conn = pymysql.connect(
        host=mysql_config['host'],
        password=mysql_config['password'],
        user=mysql_config['user'],
        database=mysql_config['database']
    )
    cursor = conn.cursor()

    name = f'`kline`'
    if modify_table_text is not None:
        str_table = "ALTER TABLE " + name + modify_table_text
        cursor.execute(str_table)
    str_col = "ALTER TABLE " + name + '\n' + modify_column_text
    cursor.execute(str_col)
    name = f'`symbols_pool`'
    if modify_table_text_sym is not None:
        str_table = "ALTER TABLE " + name + modify_table_text_sym
        cursor.execute(str_table)
    str_col = "ALTER TABLE " + name + '\n' + modify_column_text_sym
    cursor.execute(str_col)

def check():
    conn = pymysql.connect(
        host=mysql_config['host'],
        password=mysql_config['password'],
        user=mysql_config['user'],
        database=mysql_config['database']
    )
    cursor = conn.cursor()
    cursor.execute("SHOW FULL COLUMNS FROM kline;")
    for row in cursor.fetchall():
        print(row)
        break

    cursor.execute("SHOW FULL COLUMNS FROM symbols_pool;")
    for row in cursor.fetchall():
        print(row)
        break

def get_symbols_pool():
    query = "SELECT * FROM symbols_pool;"
    return read_table_to_dataframe(query)


def load_and_modify():
    tf = TickFlow(api_key="tk_14c4734a90c146ebae5677eefb55b52f")
    fetch_and_store(tf)
    modify_table_text = " COMMENT = '股票历史日线数据表，记录每只股票每日的开高低收及成交数据';"
    modify_table_text_sym = " COMMENT = '每只股票的基本信息池，包括股票代码，股票名字';"
    modify_col_text = \
        " MODIFY COLUMN symbol VARCHAR(20) COMMENT '股票代码，如600519',\
        MODIFY COLUMN name VARCHAR(50) COMMENT '股票名称，如 贵州茅台',\
        MODIFY COLUMN timestamp BIGINT COMMENT '数据入库时间戳（毫秒级），系统自动生成，查询时忽略',\
        MODIFY COLUMN trade_date DATE COMMENT '交易日期，格式YYYY-MM-DD',\
        MODIFY COLUMN trade_time VARCHAR(20) COMMENT '交易时间，格式HH:MM:SS，用于日内分时查询',\
        MODIFY COLUMN `open` DECIMAL(10,3) COMMENT '开盘价，单位：元',\
        MODIFY COLUMN high DECIMAL(10,3) COMMENT '最高价，单位：元',\
        MODIFY COLUMN low DECIMAL(10,3) COMMENT '最低价，单位：元',\
        MODIFY COLUMN `close` DECIMAL(10,3) COMMENT '收盘价，单位：元，已复权',\
        MODIFY COLUMN volume BIGINT COMMENT '成交量，单位：股（1手=100股）',\
        MODIFY COLUMN amount DECIMAL(16,2) COMMENT '成交额，单位：元';"
    modify_col_text_sym = \
        " MODIFY COLUMN symbol VARCHAR(20) COMMENT '股票代码，如600519',\
        MODIFY COLUMN name VARCHAR(50) COMMENT '股票名称，如 贵州茅台';"
    symbols_pool = get_symbols_pool()
    modify(symbols_pool, modify_col_text, modify_col_text_sym, modify_table_text, modify_table_text_sym)
    check()



















