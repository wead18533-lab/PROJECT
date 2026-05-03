import mysql.connector
from config import DB_CONFIG


def get_high_view_videos(limit=1000):
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)

    sql = """
SELECT 
    ROW_NUMBER() OVER (ORDER BY 播放量 DESC) AS 序号,
    标题, 
    视频链接, 
    播放量, 
    点赞数
FROM bilibili视频数据
WHERE 播放量 >= 1000000
LIMIT %s
"""

    cursor.execute(sql, (limit,))
    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return results


def print_results(videos):
    print(f"\n🔥 百万播放视频（共 {len(videos)} 条）\n")

    for v in videos:
        print(f"标题: {v['标题']}")
        print(f"播放量: {v['播放量']}")
        print(f"链接: {v['视频链接']}")
        print("-" * 50)