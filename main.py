import requests 
from bs4 import BeautifulSoup
import re
import tempfile
import os
from urllib.parse import quote, urlparse
import time  # 添加时间模块用于生成唯一文件名
import json
import logging
import shutil
try:
    import bypy
except ImportError:
    print("请安装bypy: pip install bypy")
    exit(1)

# 配置日志记录
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 百度网盘客户端
baidu_client = bypy.ByPy()

def sanitize_filename(filename):
    """清理文件名，移除不安全字符"""
    # 移除路径相关的危险字符
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # 限制文件名长度
    if len(sanitized) > 200:
        sanitized = sanitized[:200]
    return sanitized

def collection_list():
    url = "https://workers.vrp.moe/laplace/collections"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            list = response.json()
            return list
        else:
            logging.error(f"获取收藏列表失败: {response.status_code}")
            return []
    except Exception as e:
        logging.error(f"获取收藏列表时发生异常: {e}")
        return []

# # def list_detail():
#     list = collection_list()
#     for i in list:
#         print(i['id'])
#         print(i['name'])
#         print(i['description'])
#         print(i['relatedUsers'])
#         print('-------------------')


def imgurl_list(list_id):
    url = "https://workers.vrp.moe/bilibili/collection/"+str(list_id)
    try:
        response = requests.get(url)
        if response.status_code == 200:
            list = response.json()
            if 'data' in list and 'lottery_list' in list['data'] and len(list['data']['lottery_list']) > 0:
                id = list['data']['lottery_list'][0]['lottery_id']
                return id
            else:
                logging.warning(f"无法获取抽奖ID: {list_id}")
                return None
        else:
            logging.error(f"获取抽奖列表失败: {response.status_code}")
            return None
    except Exception as e:
        logging.error(f"获取抽奖列表时发生异常: {e}")
        return None

def img_real_url(list_id,img_id):
    url = f"https://workers.vrp.moe/bilibili/collection-info/{list_id}/{img_id}"
    try:
        response = requests.get(url)
        if response.status_code != 200:
            logging.error(f"获取图片真实URL失败: {response.status_code}")
            return
        
        list = response.json()
        if 'data' not in list:
            logging.error("响应数据格式错误")
            return
            
        act_rights = list['data']['act_rights_infos']
        if act_rights:  # 检查 act_rights 是否存在且非空
            for i in act_rights:
                imgurl = i ['resource']
                timestamp = str(int(time.time() * 1000))  # 使用毫秒时间戳
                download_img(imgurl,f"{timestamp}.jpg")
        
        collect_list = list['data']['collect_list']
        collect_chain = collect_list['collect_chain']
        if collect_chain:  # 检查 collect_chain 是否存在且非空
            for a in collect_chain:
                redeem_detail_image = a['redeem_detail_image']
                timestamp = str(int(time.time() * 1000))  # 使用毫秒时间戳
                download_img(redeem_detail_image,f"{timestamp}.jpg")
                redeem_item_image = a['redeem_item_image']
                timestamp = str(int(time.time() * 1000))  # 使用毫秒时间戳
                download_img(redeem_item_image,f"{timestamp}.jpg")
        
        collect_infos = collect_list['collect_infos']
        if collect_infos:  # 检查 collect_infos 是否存在且非空
            for b in collect_infos:
                redeem_detail_image = b['redeem_detail_image']
                timestamp = str(int(time.time() * 1000))  # 使用毫秒时间戳
                download_img(redeem_detail_image,f"{timestamp}.jpg")
                redeem_item_image = b['redeem_item_image']
                timestamp = str(int(time.time() * 1000))  # 使用毫秒时间戳
                download_img(redeem_item_image,f"{timestamp}.jpg")
        
        item_list = list['data']['item_list']
        if item_list:  # 检查 item_list 是否存在且非空
            for c in item_list:
                bb = c
                c = c["card_info"]
                cardname = sanitize_filename(c['card_name'])
                card_img = c['card_img']
                download_img(card_img,f"{cardname}1.jpg")
                card_img_download = c['card_img_download']
                download_img(card_img_download,f"{cardname}2.jpg")
                if ('video_list' in c and c['video_list'] and 
                    'video_list_download' in c and c['video_list_download'] and 
                    type(c['video_list']) == list and len(c['video_list']) > 1):
                    video_list = c['video_list']
                    videourl = video_list[1]
                    download_video(videourl,f"{cardname}1.mp4")
                    video_list_download = c['video_list_download'][1]
                    download_video(video_list_download,f"{cardname}2.mp4")
    except Exception as e:
        logging.error(f"获取图片真实URL时发生异常: {e}")


def download_img(img_url, file_name):
    try:
        # 验证URL
        parsed = urlparse(img_url)
        if not parsed.scheme or not parsed.netloc:
            logging.error(f"无效的图片URL: {img_url}")
            return False
            
        # 清理文件名
        file_name = sanitize_filename(file_name)
        full_path = os.path.join('temp', file_name)
        
        response = requests.get(img_url, timeout=30)
        if response.status_code == 200:
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, 'wb') as f:
                f.write(response.content)
            logging.info(f"图片已成功下载到: {full_path}")
            return True
        else:
            logging.error(f"下载图片失败: {response.status_code}")
            return False
    except requests.RequestException as e:
        logging.error(f"下载图片时网络请求异常: {e}")
        return False
    except Exception as e:
        logging.error(f"下载图片时发生异常: {e}")
        return False

def download_video(video_url, file_name):
    try:
        # 验证URL
        parsed = urlparse(video_url)
        if not parsed.scheme or not parsed.netloc:
            logging.error(f"无效的视频URL: {video_url}")
            return False
            
        # 清理文件名
        file_name = sanitize_filename(file_name)
        full_path = os.path.join('temp', file_name)
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(video_url, timeout=60,headers=headers)
        if response.status_code == 200:
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, 'wb') as f:
                f.write(response.content)
            logging.info(f"视频已成功下载到: {full_path}")
            return True
        else:
            logging.error(f"下载视频失败: {response.status_code}")
            return False
    except requests.RequestException as e:
        logging.error(f"下载视频时网络请求异常: {e}")
        return False
    except Exception as e:
        logging.error(f"下载视频时发生异常: {e}")
        return False

def create_baidu_folder(folder_name):
    """
    在百度网盘/bilibili目录下创建文件夹
    :param folder_name: 文件夹名称
    :return: 成功返回True，否则返回False
    """
    try:
        # 确保bilibili目录存在
        remote_path_bilibili = "/bilibili"
        result_bilibili = baidu_client.mkdir(remote_path_bilibili)
        
        # 在bilibili目录下创建子目录
        remote_path = f"/bilibili/{folder_name}"
        result = baidu_client.mkdir(remote_path)
        if result == 0:
            logging.info(f"百度网盘文件夹创建成功: {remote_path}")
            return True
        else:
            logging.error(f"百度网盘文件夹创建失败: {folder_name}")
            return False
    except Exception as e:
        logging.error(f"创建百度网盘文件夹时发生异常: {e}")
        return False


def upload_to_baidu_netdisk(local_file_path, remote_folder, remote_filename=None):
    """
    上传文件到百度网盘的bilibili目录下
    :param local_file_path: 本地文件路径
    :param remote_folder: 远程文件夹路径
    :param remote_filename: 远程文件名，如果不提供则使用本地文件名
    :return: 成功返回True，否则返回False
    """
    try:
        # 确定远程路径
        if remote_filename:
            remote_path = f"/bilibili/{remote_folder}/{remote_filename}"
        else:
            remote_path = f"/bilibili/{remote_folder}/{os.path.basename(local_file_path)}"
        
        # 上传文件
        result = baidu_client.upload(local_file_path, remote_path)
        if result == 0:
            logging.info(f"文件成功上传到百度网盘: {remote_path}")
            return True
        else:
            logging.error(f"上传到百度网盘失败: {local_file_path}")
            return False
    except Exception as e:
        logging.error(f"上传到百度网盘时发生异常: {e}")
        return False


def main():
    list_data = collection_list()
    if not list_data:
        logging.error("获取收藏列表失败，程序退出")
        return
        
    for i in list_data:
        name = sanitize_filename(i['name'])
        logging.info(f"开始处理收藏集: {name}")
        
        # 创建本地目录结构
        os.makedirs(name, exist_ok=True)
        
        # 创建markdown描述文件
        md_filename = f'{name}.md'
        try:
            with open(md_filename, 'w', encoding='utf-8') as f:
                f.write(f"# {name}\n")
                f.write(f"{i['description']}\n")
                f.write(f"收藏集ID: {i['id']}\n")
            
            # 创建百度网盘文件夹
            if create_baidu_folder(name):
                # 上传markdown文件到百度网盘
                if upload_to_baidu_netdisk(md_filename, name):
                    logging.info(f"markdown文件上传成功: {md_filename}")
                    
                    # 获取并下载图片资源
                    list_id = imgurl_list(i['id'])
                    if list_id:
                        img_real_url(i['id'], list_id)
                        
                        # 上传临时文件到百度网盘
                        if os.path.exists('temp'):
                            items = os.listdir('temp')
                            for item in items:
                                local_file_path = f'temp/{item}'
                                if upload_to_baidu_netdisk(local_file_path, name, item):
                                    os.remove(local_file_path)  # 删除本地临时文件
                                else:
                                    logging.error(f"上传文件失败: {local_file_path}")
                else:
                    logging.error(f"上传markdown文件到百度网盘失败: {md_filename}")
            else:
                logging.error(f"创建百度网盘文件夹失败: {name}")
                
        except Exception as e:
            logging.error(f"处理收藏集 {name} 时发生异常: {e}")
        
        # 清理本地markdown文件
        if os.path.exists(md_filename):
            os.remove(md_filename)

if __name__ == "__main__":
    main()
