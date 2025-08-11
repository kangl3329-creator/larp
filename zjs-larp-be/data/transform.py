import json
import re
import copy


def transform(file_path: str) -> dict:
    converted_data = convert_px_to_rem(file_path=file_path)
    converted_data = extract_goal(converted_data)
    # save_data(converted_data, file_path)


def convert_px_to_rem(file_path: str = None, divisor: float = 16.0) -> dict:
    """
    Convert all 'px' values in a JSON file to 'rem' by dividing the number by the divisor.

    :param file_path: Path to the JSON file.
    :param divisor: The number to divide by to convert px to rem.
    :return: The modified JSON data as a dictionary.
    """
    with open(file_path, 'r', encoding='utf-8') as file:
        data = file.read()

    # Regular expression to find all numbers followed by 'px'
    def replace_px(match):
        number = float(match.group(1))
        return f"{number / divisor}rem"

    # Replace all occurrences of 'numberpx' with 'number/divisorrem'
    modified_data = re.sub(r'(\d+(\.\d+)?)px', replace_px, data)

    # Convert the modified string back to JSON
    converted_data = json.loads(modified_data)
    with open(file_path.replace('-original', ''), 'w', encoding='utf-8') as file:
        json.dump(converted_data, file, ensure_ascii=False, indent=4)

    return converted_data


def extract_goal(file_path: str = None) -> dict:
    """
    Extract the goal from the data.
    :param data: The data to extract the goal from.
    :return: The extracted goal as a dictionary.
    """
    with open(file_path, 'r', encoding='utf-8') as file:
        data = file.read()
        data = json.loads(data)
    node_pattern = re.compile(r'(场景\d节点\d)小结')
    goal_pattern = re.compile(r'目标：(.*?)。')

    for key, value in data.items():
        match = node_pattern.search(key)
        if match:
            scene_key = match.group(1)
            red_goal = goal_pattern.search(
                ''.join(data[scene_key]['msg'][0]['texts']))
            blue_goal = goal_pattern.search(
                ''.join(data[scene_key]['msg'][1]['texts']))
            neutral_goal = goal_pattern.search(
                ''.join(data[scene_key]['msg'][2]['texts']))
            goal = {
                'red_goal': red_goal.group(1),
                'blue_goal': blue_goal.group(1),
                'neutral_goal': neutral_goal.group(1)
            }
            data[key]['msg'][0]['texts'] = [
                json.dumps(goal, ensure_ascii=False)]
    with open(file_path.replace('-original', '-goal'), 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    # return goal

def reward_titles(file_path: str = None) -> dict:
    """
    Extract the goal from the data.
    :param data: The data to extract the goal from.
    :return: The extracted goal as a dictionary.
    """
    with open(file_path, 'r', encoding='utf-8') as file:
        data = file.read()
        data = json.loads(data)
    node_pattern = re.compile(r'^场景\d节点\d$')

    for key, value in data.items():
        match = node_pattern.search(key)
        if match:
            
            for index in range(0, 3):
                _data = {}
                for _key, _value in data[key]['msg'][index].items():
                    if _key == 'texts':
                        _data['title'] = _value[0]
                        _data[_key] = []
                    else:
                        _data[_key] = _value
                data[key]['msg'][index] = _data
    with open(file_path.replace('-original', '-reward-titles'), 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    # return goal
    
def reward_titles_time_extract(file_path: str = None) -> dict:
    """
    Extract the goal from the data.
    :param data: The data to extract the goal from.
    :return: The extracted goal as a dictionary.
    """
    with open(file_path, 'r', encoding='utf-8') as file:
        data = file.read()
        data = json.loads(data)
    node_pattern = re.compile(r'^场景\d节点\d')
    time_pattern = re.compile(r'^<b>时间：</b>(.*?)<br>')
    
    # <b>时间：</b>12点30分<br>
    # <div style='text-align:center; font-size:14px; font-weight:bold'>事件动态（时间：12点30分）</div>

    for key, value in data.items():
        match = node_pattern.search(key)
        if match:
            if '小结' not in key:
                for index in range(0, 3):
                    title = data[key]['msg'][index]['title']
                    time_match = time_pattern.search(title)
                    time = time_match.group(1)
                    rest = title.replace(time_match.group(0), '')
                    data[key]['msg'][index]['title'] = f"<div style='text-align:center; font-size:14px; font-weight:bold'>事件动态（{time}）</div>{rest}"
            else:
                index = 0
                title = data[key]['msg'][index]['title']
                print(title)
                time_match = time_pattern.search(title)
                time = time_match.group(1)
                rest = title.replace(time_match.group(0), '')
                data[key]['msg'][index]['title'] = f"<div style='text-align:center; font-size:14px; font-weight:bold'>事件动态（{time}）</div>{rest}"
    with open(file_path.replace('-original', '-reward-titles-time-extract'), 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def save_data(converted_data: dict, file_path: str) -> None:
    # Write the converted data back to a new file
    with open(file_path.replace('-original', ''), 'w', encoding='utf-8') as file:
        json.dump(converted_data, file, ensure_ascii=False, indent=4)


# Example usage
if __name__ == '__main__':
    convert_px_to_rem(file_path='lixinsha-scene-original.json')
    # reward_titles_time_extract(file_path='lixinsha-scene-original.json')