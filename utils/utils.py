import json
import os

def fetch_config(file_name: str) -> dict:
    config_folder = os.getenv('CONFIG_FOLDER')
    try:
        with open(os.path.join(config_folder, file_name), 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f'{os.path.join(config_folder, file_name)} does not exist!')
    except json.JSONDecodeError:
        print('Failed to parse config JSON')
    return {}