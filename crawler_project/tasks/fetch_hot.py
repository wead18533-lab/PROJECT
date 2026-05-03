import time
from bilibili_fetcher import fetch_hot_videos
from parser import parse_video
from db import insert_video


def run(pages=3):
    for page in range(1, pages + 1):
        print(f"\n🔥 抓取热门榜 第 {page} 页...")

        videos = fetch_hot_videos(page)

        for v in videos:
            try:
                parsed = parse_video(
                v,
                source="热门",
                keyword="热门榜"
        )

        # ✅ 新增
                if not parsed:
                    continue

                if parsed["播放量"] < 100000:
                    continue

                insert_video(parsed)

                print(f"✔ 热门 - {parsed['标题']}")
                time.sleep(1)

            except Exception as e:
                print("❌ 错误:", e)