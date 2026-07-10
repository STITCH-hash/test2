from aibot import WSClient, WSClientOptions, generate_req_id
from env.env_manager import eM
from utils.text_handle import text_handle_function


async def function(query):
    sql_text, result = text_handle_function(query)
    return f"生成的sql指令为: {sql_text},\n模型再推理结果为: {result}"

bot_id = eM.get('WECHAT_BOT_ID')
secret = eM.get('WECHAT_BOT_SECRET')

ws_client = WSClient(WSClientOptions(bot_id, secret))

@ws_client.on('authenticated')
async def on_authenticated():
    print('✅ 与企微服务器连接并认证成功！')


@ws_client.on('message.text')
async def on_text(frame):
    content = frame.get('body', {}).get('text', {}).get('content', '')
    print(f'收到消息: {content}')

    stream_id = generate_req_id('stream')

    await ws_client.reply_stream(frame, stream_id, '等待数据查找', finish=True)

    response_text = await function(content)

    await ws_client.reply_stream(frame, stream_id, f'{response_text}', finish=True)

def start_bot():
    ws_client.run()

# 4. 启动客户端
if __name__ == "__main__":
    ws_client.run()