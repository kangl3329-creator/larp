# -*- coding: utf-8 -*-

from app.utils.tools import get_config
from app.utils.base_robot import BaseRobot
import json
import requests
import pandas as pd
import math


class MultidimensionTable(BaseRobot):

    def to_dict(self, data: pd.DataFrame = None):
        for key in data.columns:
            if data[key].dtype == 'datetime64[ns]':
                # --- START OF FIX ---
                # 1. 确保数据是 datetime 对象
                series = pd.to_datetime(data[key])

                # 2. 关键修复: 处理时区。
                #    如果时间是“天真”的(naive, 没有时区信息)，我们必须假定它是
                #    服务器所在的本地时间(通常是 'Asia/Shanghai', 即东八区)。
                #    我们为其“本地化”时区，这样后续转换为Unix时间戳才会正确。
                if series.dt.tz is None:
                    series = series.dt.tz_localize('Asia/Shanghai')

                # 3. 转换为飞书API要求的Unix时间戳（毫秒）。
                #    .astype(int) 会将时区感知的时间正确转换为从UTC纪元开始的纳秒数。
                #    我们使用整数除法 // 1000000 得到毫秒。
                data[key] = series.astype(int) // 1000000
                # --- END OF FIX ---
            elif key == 'user_choices':
                data[key] = data[key].apply(
                    lambda x: [str(item) for item in x.split(',')] if isinstance(x, str) and x else []
                )
            elif key == 'best_choices':
                def robust_choice_converter(x):
                    # 如果是字符串，则分割
                    if isinstance(x, str):
                        return [item for item in x.split(',') if item] # 过滤空字符串
                    # 如果已经是列表，则直接返回（这是最重要的修改！）
                    elif isinstance(x, list):
                        return x
                    # 其他情况（如None, NaN），返回空列表
                    else:
                        return []
                data[key] = data[key].apply(robust_choice_converter)
        data = data.to_dict(orient='records')
        return data

    def insert_data2table(self, insert_data: pd.DataFrame = None, table_name='', table_id=''):
        insert_data.fillna('', inplace=True)
        if insert_data.shape[0] == 0:
            return
        data_list = self.to_dict(insert_data)
        page_size = 500
        total_page = math.ceil(len(insert_data) / page_size)
        global_config = get_config()
        table_config = global_config.get(
            'multidimension_table').get(table_name)
        token = table_config.get('token')
        table_id = table_config.get(table_id)
        url = 'https://open.feishu.cn/open-apis/bitable/v1/apps/{}/tables/{}/records/batch_create'.format(
            token, table_id)
        for page in range(0, total_page):
            insert_data = data_list[page*page_size: (page+1)*page_size]
            data = {
                'records': []
            }
            for item in insert_data:
                data['records'].append({
                    'fields': item
                })
            data = json.dumps(data)
            headers = {
                'Authorization': 'Bearer {}'.format(self.tenant_access_token),
                'Content-Type': 'application/json; charset=utf-8'
            }
            response = requests.post(
                url=url, headers=headers, data=data).json()
        return response

    def _retrieve(self, filter=None, table_name='', table_id='', page_size=500, page_token=None):
        global_config = get_config()
        table_config = global_config.get(
            'multidimension_table').get(table_name)
        token = table_config.get('token')
        table_id = table_config.get(table_id)
        url = f'https://open.feishu.cn/open-apis/bitable/v1/apps/{token}/tables/{table_id}/records/search?page_size={page_size}'
        body = {}
        if filter:
            body['filter'] = filter
        if page_token:
            url += '&page_token={}'.format(page_token)
        headers = {
            'Authorization': 'Bearer {}'.format(self.tenant_access_token),
            'Content-Type': 'application/json; charset=utf-8'
        }
        response = requests.post(url=url, headers=headers, data=json.dumps(body)).json()
        page_token = None
        if response.get('data', {}).get('has_more', False):
            page_token = response['data']['page_token']
        if response['msg'] != 'success':
            return pd.DataFrame(), None
        response = response['data']['items']
        res = []
        for item in response:
            item['fields']['record_id'] = item['record_id']
            item = item['fields']
            keys = item.keys()
            for key in keys:
                if isinstance(item[key], list) and len(item[key]) >= 1 and isinstance(item[key][0], dict) and item[key][0].get('type') == 'text':
                    item[key] = '\n'.join([_item['text'] for _item in item[key]])
            res.append(item)
        response = res
        response = pd.DataFrame(data=response)
        return res, page_token

    def retrieve(self, filter=None, table_name='', table_id='', page_size=500, page_token=None, total_num=500)->pd.DataFrame:
        res = []
        total = 0
        if total_num < page_size:
            page_size = total_num
        while True and total < total_num:
            data, page_token = self._retrieve(
                filter=filter, table_name=table_name, table_id=table_id, page_size=page_size, page_token=page_token)
            res.extend(data)
            total += len(data)
            if not page_token:
                break
        res = pd.DataFrame(data=res)
        res = res[0: total_num]
        return res

    def update_data2table(self, update_data=[{}], table_name='', table_id=''):
        data = {
            'records': []
        }
        for item in update_data:
            record_id = item.get('record_id')
            del item['record_id']
            data['records'].append({
                'record_id': record_id,
                'fields': item
            })
        global_config = get_config()
        table_config = global_config.get(
            'multidimension_table').get(table_name)
        token = table_config.get('token')
        table_id = table_config.get(table_id)
        url = 'https://open.feishu.cn/open-apis/bitable/v1/apps/{}/tables/{}/records/batch_update'.format(
            token, table_id)
        data = json.dumps(data)
        headers = {
            'Authorization': 'Bearer {}'.format(self.tenant_access_token),
            'Content-Type': 'application/json; charset=utf-8'
        }
        response = requests.post(url=url, headers=headers, data=data).json()
        return response


if __name__ == '__main__':
    table = MultidimensionTable(table_name='quantum_news')
