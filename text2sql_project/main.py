import os

from app import desktop
from env.env_manager import eM
import bot.link as link
import flet as ft
from database.vector_database import vectorize
from info.data_dic import data_dict
from download_data import load_and_modify
from app import desktop
from app.server import app




def run_wechetbot():
    link.start_bot()

def run_desktop():
    ft.app(target=desktop.desktop_main)

def main():
    eM.check_required_env()
    if eM.get('LOAD_DATA') == 'True':
        load_and_modify()
    ill = []
    for d in data_dict:
        for key, value in d.items():
            ill.append(key)
    if eM.get('VECTORIZE') == 'True':
        vectorize(data_dict, ill,
                  path=os.path.join('.', 'info', 'data_dictory_db'),
                  api_key=eM.get('VEC_API_KEY'), model=eM.get('VEC_MODEL'),
                  base_url=eM.get('VEC_BASE_URL'), name='data_dictory'
                  )
    rebot = eM.get('USE_ROBOT')
    desk = eM.get('USE_DESKTOP')
    server = eM.get('USE_SERVER')
    if rebot == 'True':
        run_wechetbot()
    elif desk == 'True':
        run_desktop()
    elif server =='True':
        app.main()



if __name__ == '__main__':
    main()