import pandas as pd

def preprocess_time(df):
    df = df.copy()

    # ✅ 强制转换 + 容错
    df["发布时间"] = pd.to_datetime(df["发布时间"], errors="coerce")

    # 删除无效时间
    df = df.dropna(subset=["发布时间"])

    df["日期"] = df["发布时间"].dt.date
    df["月份"] = df["发布时间"].dt.to_period("M")

    return df

def daily_stats(df):
    return df.groupby("日期").agg({
        "播放量": "mean",
        "点赞数": "mean"
    }).reset_index()


def hot_trend(df, threshold=1000000):
    hot_df = df[df["播放量"] > threshold]
    return hot_df.groupby("日期").size().reset_index(name="爆款数量")


def keyword_trend(df, keyword):
    df["命中"] = df["AI总结"].str.contains(keyword, na=False)
    return df[df["命中"]].groupby("日期").size().reset_index(name="数量")


def tag_trend(df, tag):
    df["命中"] = df["标签"].str.contains(tag, na=False)
    return df[df["命中"]].groupby("日期").size().reset_index(name="数量")