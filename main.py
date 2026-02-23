import requests # 可以保留导入，但后续会用 cloudscraper
import cloudscraper # 导入 cloudscraper
from bs4 import BeautifulSoup
import re
import tempfile
import os
from urllib.parse import quote
import time  # 添加时间模块用于生成唯一文件名
import json

base_url = "http://openlist.xn--estn41aqtae4v.xyz"

def get_token():
    login_url = base_url + "/api/auth/login"
    payload = {
        "username": "admin",
        "password": "whut2023",
        "otp_code": "123456"
    }
    headers_login = {'Content-Type': 'application/json'}
    try:
        response = requests.post(login_url, headers=headers_login, json=payload)
        if response.status_code == 200:
            result = response.json()
            if result.get('code') == 200:
                print("登录成功")
                return result['data']['token']
            else:
                print(f"登录失败: {result.get('message')}")
                return None
        else:
            print(f"登录请求失败: {response.status_code}")
            return None
    except Exception as e:
        print(f"获取token时发生异常: {e}")
        return None


def get_open_list(token):
    list_url = base_url + "/api/fs/list"
    payload = json.dumps({
                        "path": "/蓝奏云/哔哩哔哩收藏集/",
                        "password": "",
                        "refresh": False,
                        "page": 1,
                        "per_page": 30
                        })
    headers = {
    'Authorization': f'{token}',
    'Content-Type': 'application/json'
    }
    response = requests.request("POST", list_url, headers=headers, data=payload)
    return response.text


def mkdir(token,path):
    url = base_url + "/api/fs/mkdir"
    payload = json.dumps({
    "path": "/蓝奏云/哔哩哔哩收藏集/"+path
    })
    headers = {
    'Authorization': f'{token}',
    'Content-Type': 'application/json'
    }

    response = requests.request("POST", url, headers=headers, data=payload)
    if response.status_code == 200:
        return True
    else:
        return False

def rename(token,path,new_name):
    url = base_url + "/api/fs/rename"
    payload = json.dumps({
    "path": "/蓝奏云/哔哩哔哩收藏集/"+path,
    "name": new_name
    })
    headers = {
    'Authorization': f'{token}',
    'Content-Type': 'application/json'
    }
    response = requests.request("POST", url, headers=headers, data=payload)
    if response.status_code == 200:
        return True
    else:
        return False
def post_file(token,path,file_path):
    url = base_url + "/api/fs/put"
    with open(file_path, 'rb') as f:
        payload = f.read()
    encoded_path = quote(f'/蓝奏云/哔哩哔哩收藏集/{path}')
    headers = {
       'file-path': encoded_path,
       'As-Task': '',
       'Last-Modified': '',
       'Authorization': token,
       'Content-Type': 'application/octet-stream'
    }
    response = requests.put(url, headers=headers, data=payload)
    if response.status_code == 200:
        return True
    else:
        return False

def collection_list():
    url = "https://workers.vrp.moe/laplace/collections"
    response = requests.get(url)
    list = response.json()
    return list

def list_detail():
    list = collection_list()
    for i in list:
        print(i['id'])
        print(i['name'])
        print(i['description'])
        print(i['relatedUsers'])
        print('-------------------')


def imgurl_list(list_id):
    url = "https://workers.vrp.moe/bilibili/collection/"+str(list_id)
    response = requests.get(url)
    list = response.json()
    id = list['data']['lottery_list'][0]['lottery_id']
    return id

def img_real_url(list_id,img_id):
    url = f"https://workers.vrp.moe/bilibili/collection-info/{list_id}/{img_id}"
    response = requests.get(url)
    list = response.json()
    act_rights = list['data']['act_rights_infos']
    for i in act_rights:
        imgurl = i ['resource']
    collect_list = list['data']['collect_list']
    collect_chain = collect_list['collect_chain']
    for a in collect_chain:
        redeem_detail_image = a['redeem_detail_image']
        redeem_item_image = a['redeem_item_image']
    collect_infos = collect_list['collect_infos']
    for b in collect_infos:
        redeem_detail_image = b['redeem_detail_image']
        redeem_item_image = b['redeem_item_image']
    item_list = list['data']['item_list']
    for c in item_list:
        cardname = c['cardname']
        card_img = c['card_img']
        card_img_download = c['card_img_download']
        if 'video_list' in c:
            video_list = c['video_list']
            videourl = video_list[1]
            video_list_download = c['video_list_download'][1]
    
def download_img(img_url,file_name):
    response = requests.get(img_url)
    if response.status_code == 200:
        with open(file_name, 'wb') as f:
            f.write(response.content)
        return True
    else:
        print(f"下载图片失败: {response.status_code}")
        return False

def download_video(video_url,file_name):
    response = requests.get(video_url)
    if response.status_code == 200:
        with open(file_name, 'wb') as f:
            f.write(response.content)
        return True
    else:
        print(f"下载视频失败: {response.status_code}")
        return False

imgurl_list(109390)


# list_detail()

















# token = get_token()
# result = get_open_list(token)
# print(result)



