import pandas as pd
from db_reader import get_conn

def load_data():
    conn = get_conn()

    sql = """
    SELECT 
        标题,
        视频ID,
        视频链接,
        播放量,
        点赞数,
        投币数,
        收藏数,
        转发数,
        AI总结,
        标签,
        简介,
        发布时间,
        作者,
        作者ID
    FROM bilibili视频数据
    """

    df = pd.read_sql(sql, conn)
    conn.close()

    # ✅ 防止空值炸
    df.fillna("", inplace=True)

    return df