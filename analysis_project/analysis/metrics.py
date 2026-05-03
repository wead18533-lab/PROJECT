def add_metrics(df):
    df = df.copy()

    # ✅ 防止除0
    df["播放量"] = df["播放量"].replace(0, 1)

    df["点赞率"] = df["点赞数"] / df["播放量"]
    df["投币率"] = df["投币数"] / df["播放量"]
    df["收藏率"] = df["收藏数"] / df["播放量"]   # ✅ 修复字段名

    df["点赞率"] = df["点赞率"].fillna(0)
    df["投币率"] = df["投币率"].fillna(0)
    df["收藏率"] = df["收藏率"].fillna(0)

    df["质量分"] = (
        0.4 * df["点赞率"] +
        0.3 * df["投币率"] +
        0.3 * df["收藏率"]
    )

    return df