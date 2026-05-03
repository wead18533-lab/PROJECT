import pandas as pd


# 🔥 标题长度 vs 播放量
def title_length_analysis(df):
    df = df.copy()
    df["标题长度"] = df["标题"].apply(len)

    return df.groupby("标题长度")["播放量"].mean().reset_index()


# 🔥 爆款分析
def hot_video_analysis(df, threshold=1000000):
    hot_df = df[df["播放量"] > threshold]

    return {
        "爆款数量": len(hot_df),
        "平均播放": hot_df["播放量"].mean() if len(hot_df) > 0 else 0,
        "平均点赞率": hot_df["点赞率"].mean() if len(hot_df) > 0 else 0,
    }


# 🔥 爆款关键词
def hot_keywords(df):
    from .keyword_analysis import keyword_with_views

    hot_df = df[df["播放量"] > 1000000]
    return keyword_with_views(hot_df)