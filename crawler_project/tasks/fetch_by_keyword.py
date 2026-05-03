import requests
import time
import random
from config import HEADERS
from parser import parse_video
from db import insert_video


def fetch_by_keyword(keyword, pages=3):
    print(f"\n🔍 抓取关键词: {keyword}")

    orders = ["totalrank"]

    for page in range(1, pages + 1):

        order = random.choice(orders)

        url = "https://api.bilibili.com/x/web-interface/search/type"
        params = {
            "search_type": "video",
            "keyword": keyword,
            "page": page,
            "order": order
        }

        try:
            resp = requests.get(url, headers=HEADERS, params=params, timeout=10)

            if resp.status_code != 200:
                print(f"❌ 请求失败: {resp.status_code}")
                time.sleep(5)
                continue

            data = resp.json()

        except Exception:
            print("❌ JSON解析失败（被限流）")
            time.sleep(5)
            continue

        videos = data.get("data", {}).get("result", [])

        for v in videos:
            try:
                parsed = parse_video(v, source="搜索", keyword=keyword)

        # ✅ 新增
                if not parsed:
                    continue

                if parsed["播放量"] < 100000:
                    continue

                insert_video(parsed)

                print(f"✔ {keyword} - {parsed['标题']}")
                time.sleep(random.uniform(1, 3))

            except Exception as e:
                print("❌ 错误:", e)