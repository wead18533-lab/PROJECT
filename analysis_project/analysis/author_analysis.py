# 作者数据分析模块

import pandas as pd
from collections import Counter


def author_statistics(df):
    """
    按作者统计视频数据
    返回：作者、视频数量、总播放量、平均播放量、总点赞、平均点赞、总投币、总收藏、总转发等
    """
    
    # 过滤有作者信息的数据
    df_with_author = df[df["作者"] != ""]
    
    if df_with_author.empty:
        return None
    
    # 按作者分组统计
    author_stats = df_with_author.groupby("作者").agg({
        "视频ID": "count",
        "播放量": ["sum", "mean", "max"],
        "点赞数": ["sum", "mean"],
        "投币数": ["sum", "mean"],
        "收藏数": ["sum", "mean"],
        "转发数": ["sum", "mean"],
    }).round(2)
    
    # 重命名列
    author_stats.columns = [
        "视频数量", "总播放量", "平均播放量", "最高播放量",
        "总点赞", "平均点赞",
        "总投币", "平均投币",
        "总收藏", "平均收藏",
        "总转发", "平均转发"
    ]
    
    # 排序：按总播放量降序
    author_stats = author_stats.sort_values("总播放量", ascending=False)
    
    return author_stats.head(20)  # 返回TOP20作者


def author_engagement_analysis(df):
    """
    分析作者的互动表现（点赞率、投币率、收藏率、转发率）
    """
    
    df_with_author = df[df["作者"] != ""].copy()
    
    if df_with_author.empty:
        return None
    
    # 计算互动率
    df_with_author["点赞率"] = (df_with_author["点赞数"] / df_with_author["播放量"]).fillna(0) * 100
    df_with_author["投币率"] = (df_with_author["投币数"] / df_with_author["播放量"]).fillna(0) * 100
    df_with_author["收藏率"] = (df_with_author["收藏数"] / df_with_author["播放量"]).fillna(0) * 100
    df_with_author["转发率"] = (df_with_author["转发数"] / df_with_author["播放量"]).fillna(0) * 100
    
    # 按作者分组计算平均互动率
    author_engagement = df_with_author.groupby("作者").agg({
        "视频ID": "count",
        "点赞率": "mean",
        "投币率": "mean",
        "收藏率": "mean",
        "转发率": "mean",
        "播放量": "mean"
    }).round(4)
    
    author_engagement.columns = ["视频数量", "平均点赞率", "平均投币率", "平均收藏率", "平均转发率", "平均播放量"]
    
    # 按平均转发率排序
    author_engagement = author_engagement.sort_values("平均转发率", ascending=False)
    
    return author_engagement.head(20)


def author_content_analysis(df, author_name):
    """
    深度分析某个作者为什么火
    - 标签分析
    - 标题特征分析
    - 发布时间分析
    - 播放量分布
    """
    
    # 获取该作者的所有视频
    author_videos = df[df["作者"] == author_name].copy()
    
    if author_videos.empty:
        return {
            "error": f"作者 {author_name} 没有找到"
        }
    
    result = {
        "作者": author_name,
        "视频总数": len(author_videos),
        "总播放量": int(author_videos["播放量"].sum()),
        "平均播放量": float(author_videos["播放量"].mean()),
        "最高播放量": int(author_videos["播放量"].max()),
        "总点赞": int(author_videos["点赞数"].sum()),
        "平均互动指数": float((author_videos["点赞数"] + author_videos["投币数"] * 2 + author_videos["收藏数"] * 1.5 + author_videos["转发数"] * 2).mean())
    }
    
    # ===== 标签分析 =====
    tags_list = []
    for tags_str in author_videos["标签"]:
        if tags_str:
            tags_list.extend([tag.strip() for tag in str(tags_str).split(",")])
    
    if tags_list:
        tag_counts = Counter(tags_list)
        result["top_tags"] = tag_counts.most_common(10)
    else:
        result["top_tags"] = []
    
    # ===== 标题长度分析 =====
    author_videos["标题长度"] = author_videos["标题"].str.len()
    result["平均标题长度"] = float(author_videos["标题长度"].mean())
    result["最高播放量视频"] = {
        "标题": author_videos.loc[author_videos["播放量"].idxmax(), "标题"],
        "播放量": int(author_videos["播放量"].max()),
        "标签": author_videos.loc[author_videos["播放量"].idxmax(), "标签"]
    }
    
    # ===== 发布时间分析 =====
    author_videos["发布日期"] = pd.to_datetime(author_videos["发布时间"], errors="coerce").dt.date
    pub_by_date = author_videos.groupby("发布日期").size().to_dict()
    result["发布频率"] = len(pub_by_date)  # 活跃天数
    
    # ===== 互动指标 =====
    result["平均点赞率"] = float((author_videos["点赞数"] / author_videos["播放量"]).mean() * 100)
    result["平均投币率"] = float((author_videos["投币数"] / author_videos["播放量"]).mean() * 100)
    result["平均收藏率"] = float((author_videos["收藏数"] / author_videos["播放量"]).mean() * 100)
    result["平均转发率"] = float((author_videos["转发数"] / author_videos["播放量"]).mean() * 100)
    
    # ===== 标题关键词 =====
    title_keywords = []
    for title in author_videos["标题"]:
        if title:
            title_keywords.extend(title.split())
    
    if title_keywords:
        keyword_counts = Counter(title_keywords)
        result["标题关键词"] = keyword_counts.most_common(10)
    else:
        result["标题关键词"] = []
    
    return result


def author_comparison(df, author1, author2):
    """
    对比两位作者的数据表现
    """
    
    data1 = df[df["作者"] == author1]
    data2 = df[df["作者"] == author2]
    
    if data1.empty or data2.empty:
        return {"error": "一个或两个作者未找到"}
    
    comparison = {
        author1: {
            "视频数": len(data1),
            "总播放量": int(data1["播放量"].sum()),
            "平均播放量": float(data1["播放量"].mean()),
            "平均点赞率": float((data1["点赞数"] / data1["播放量"]).mean() * 100),
            "平均投币率": float((data1["投币数"] / data1["播放量"]).mean() * 100),
            "平均收藏率": float((data1["收藏数"] / data1["播放量"]).mean() * 100),
        },
        author2: {
            "视频数": len(data2),
            "总播放量": int(data2["播放量"].sum()),
            "平均播放量": float(data2["播放量"].mean()),
            "平均点赞率": float((data2["点赞数"] / data2["播放量"]).mean() * 100),
            "平均投币率": float((data2["投币数"] / data2["播放量"]).mean() * 100),
            "平均收藏率": float((data2["收藏数"] / data2["播放量"]).mean() * 100),
        }
    }
    
    return comparison
