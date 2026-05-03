def get_hot_videos(df, threshold=1000000):
    return df[df["播放量"] > threshold]


def top_videos(df, n=10):
    return df.sort_values("播放量", ascending=False).head(n)


def top_quality(df, n=10):
    return df.sort_values("质量分", ascending=False).head(n)