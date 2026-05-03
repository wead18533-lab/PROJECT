import requests
from config import HEADERS

# 热门榜
def fetch_hot_videos(page=1):
    url = "https://api.bilibili.com/x/web-interface/popular"
    params = {"pn": page}

    resp = requests.get(url, headers=HEADERS, params=params)
    resp.raise_for_status()

    return resp.json()["data"]["list"]


# 标签
def fetch_tags(bvid):
    url = "https://api.bilibili.com/x/tag/archive/tags"
    params = {"bvid": bvid}

    resp = requests.get(url, headers=HEADERS, params=params)
    if resp.status_code != 200:
        return []

    return [tag["tag_name"] for tag in resp.json().get("data", [])]


# 简介
def fetch_desc(bvid):
    url = "https://api.bilibili.com/x/web-interface/view"
    params = {"bvid": bvid}

    resp = requests.get(url, headers=HEADERS, params=params)
    if resp.status_code != 200:
        return ""

    return resp.json()["data"]["desc"]