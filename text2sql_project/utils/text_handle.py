from env.env_manager import eM
from utils.prompt import create_prompt
from utils.llm_chat import call_llm, reinfer
from database.engine import running_result


def text_handle_function(query):
    api_key = eM.get('VEC_API_KEY')
    base_url = eM.get('VEC_BASE_URL')
    model = eM.get('VEC_MODEL')
    pro = create_prompt(query, api_key=api_key, base_url=base_url, model=model)
    text_api = eM.get('TEXT2SQL_API_KEY')
    text_base_url = eM.get('TEXT2SQL_BASE_URL')
    text_model = eM.get('TEXT2SQL_MODEL')
    result = call_llm(pro, text_api, text_model, text_base_url)
    ans = running_result(result)
    text_api = eM.get('CHAT_API_KEY')
    text_base_url = eM.get('CHAT_BASE_URL')
    text_model = eM.get('CHAT_MODEL')
    return result, reinfer(query, ans, text_api, text_model, text_base_url)