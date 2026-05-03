def generate_insight(df):
    total = len(df)
    avg_views = int(df["播放量"].mean())
    avg_like = df["点赞率"].mean()

    hot_df = df[df["播放量"] > 1000000]

    hot_ratio = len(hot_df) / total if total > 0 else 0

    return {
        "summary": f"""
当前共分析 {total} 条视频，
平均播放量 {avg_views}，
平均点赞率 {avg_like:.2%}。

爆款视频占比 {hot_ratio:.2%}，
说明该赛道 {'竞争激烈' if hot_ratio < 0.1 else '存在机会'}。
"""
    }