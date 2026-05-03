from tasks.fetch_hot import run as fetch_hot
from tasks.fetch_by_keyword import fetch_by_keyword
from analysis.filter_high_view import get_high_view_videos, print_results
from db import ensure_author_columns

if __name__ == "__main__":
    
    # 初始化数据库字段
    print("🔧 初始化数据库...")
    ensure_author_columns()

    # 热门榜
    fetch_hot(pages=3)

    # 关键词池
    keywords = [
    "百万播放",
    "自由", "自律", "正念", "早起", "冥想",
    "写作", "编程", "设计", "演讲", "营销",
    "投资", "保险", "买房", "租房", "搬家",
    "相亲", "婚姻", "丁克", "退休", "遗产"
]

    for kw in keywords:
        fetch_by_keyword(kw, pages=5)

videos = get_high_view_videos(100)
print_results(videos)