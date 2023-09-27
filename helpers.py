import json


def load_json(file_name: str) -> json:
    with open(f'{file_name}.json', 'r') as f:
        return json.load(f)
