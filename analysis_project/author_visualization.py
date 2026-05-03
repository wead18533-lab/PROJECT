# 作者数据可视化模块

from pyecharts.charts import Bar, Scatter
from pyecharts import options as opts
import os


def ensure_static_dir():
    if not os.path.exists("static"):
        os.makedirs("static")


def generate_author_rank(author_stats, filename="author_rank.html"):
    """
    生成作者排行图
    按总播放量排序，展示TOP20作者
    """
    ensure_static_dir()
    
    if author_stats is None or author_stats.empty:
        return
    
    authors = author_stats.index.tolist()[:20]
    views = author_stats["总播放量"].tolist()[:20]
    
    bar = (
        Bar()
        .add_xaxis(authors)
        .add_yaxis("总播放量", views)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="作者播放量排行TOP20"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45))
        )
    )
    
    bar.render(f"static/{filename}")


def generate_author_videos_count(author_stats, filename="author_videos_count.html"):
    """
    生成作者视频数量排行图
    """
    ensure_static_dir()
    
    if author_stats is None or author_stats.empty:
        return
    
    authors = author_stats.index.tolist()[:15]
    counts = author_stats["视频数量"].tolist()[:15]
    
    bar = (
        Bar()
        .add_xaxis(authors)
        .add_yaxis("视频数量", counts)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="作者视频数量TOP15"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45))
        )
    )
    
    bar.render(f"static/{filename}")


def generate_author_engagement(author_engagement, filename="author_engagement.html"):
    """
    生成作者互动率排行图
    展示平均点赞率、投币率、收藏率、转发率
    """
    ensure_static_dir()
    
    if author_engagement is None or author_engagement.empty:
        return
    
    authors = author_engagement.index.tolist()[:15]
    like_rates = (author_engagement["平均点赞率"].tolist()[:15])
    coin_rates = (author_engagement["平均投币率"].tolist()[:15])
    fav_rates = (author_engagement["平均收藏率"].tolist()[:15])
    share_rates = (author_engagement["平均转发率"].tolist()[:15])
    
    bar = (
        Bar()
        .add_xaxis(authors)
        .add_yaxis("点赞率(%)", like_rates)
        .add_yaxis("投币率(%)", coin_rates)
        .add_yaxis("收藏率(%)", fav_rates)
        .add_yaxis("转发率(%)", share_rates)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="作者互动率分析TOP15"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45)),
            yaxis_opts=opts.AxisOpts(name="互动率 (%)")
        )
    )
    
    bar.render(f"static/{filename}")


def generate_author_performance_scatter(df, filename="author_performance.html"):
    """
    生成作者表现散点图
    X轴：视频数量，Y轴：平均播放量
    """
    ensure_static_dir()
    
    df_with_author = df[df["作者"] != ""].copy()
    
    if df_with_author.empty:
        return
    
    author_perf = df_with_author.groupby("作者").agg({
        "视频ID": "count",
        "播放量": "mean"
    }).reset_index()
    
    author_perf.columns = ["作者", "视频数量", "平均播放量"]
    author_perf = author_perf.sort_values("平均播放量", ascending=False).head(30)
    
    scatter = (
        Scatter()
        .add_xaxis(author_perf["视频数量"].tolist())
        .add_yaxis("平均播放量", author_perf["平均播放量"].tolist())
        .set_global_opts(
            title_opts=opts.TitleOpts(title="作者表现散点图（视频数 vs 平均播放量）"),
            xaxis_opts=opts.AxisOpts(name="视频数量"),
            yaxis_opts=opts.AxisOpts(name="平均播放量")
        )
    )
    
    scatter.render(f"static/{filename}")
