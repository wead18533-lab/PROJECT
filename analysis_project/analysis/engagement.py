def engagement_stats(df):
    return {
        "平均播放量": df["播放量"].mean(),
        "平均点赞率": df["点赞率"].mean(),
        "平均投币率": df["投币率"].mean(),
        "平均收藏率": df["收藏率"].mean(),
    }