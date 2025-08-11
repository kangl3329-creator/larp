import os
from configobj import ConfigObj
import json

from functools import lru_cache

def get_root_path():
    this_file_name = 'app/utils/tools.py'
    return os.path.dirname(os.path.abspath(__file__).replace(this_file_name, ''))


@lru_cache(maxsize=10)
def get_config():
    file_path = 'application.cfg'
    #config_path = os.path.join(get_root_path(), file_path)
    config_path = "D:/zjs/larp/zjs-larp-be/application.cfg"
    config = ConfigObj(config_path)
    return config

def get_json_file(file_path):
    # file_path = os.path.join(
    #     get_root_path(), file_path)
    file_path = "D:/zjs/larp/zjs-larp-be/" + file_path
    with open(file_path, encoding='utf-8') as template:
        data = json.loads(template.read())
    return data




if __name__ == '__main__':
    print(get_root_path())