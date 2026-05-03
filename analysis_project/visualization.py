from pyecharts.charts import Bar, Line, Pie, Scatter, Boxplot
from pyecharts import options as opts
import os
import pandas as pd


# =========================
# 📁 确保 static 目录存在
# =========================
def ensure_static_dir():
    if not os.path.exists("static"):
        os.makedirs("static")


# =========================
# 🌥 词云
# =========================
def generate_wordcloud(data, filename="wordcloud.html"):
    ensure_static_dir()

    wc = (
        WordCloud()
        .add(
            "",
            data,
            word_size_range=[20, 120],
            shape="circle"
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(title="关键词词云")
        )
    )

    wc.render(f"static/{filename}")
# =========================
# 📊 柱状图（关键词频率）
# =========================
def generate_bar(data, filename="bar.html"):
    ensure_static_dir()

    words = [i[0] for i in data]
    counts = [i[1] for i in data]

    bar = (
        Bar()
        .add_xaxis(words)
        .add_yaxis("频率", counts)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="关键词频率"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45))
        )
    )

    bar.render(f"static/{filename}")


# =========================
# 🔥 爆款排行榜
# =========================
def generate_top_videos_bar(df, filename="top_videos.html"):
    ensure_static_dir()

    df = df.sort_values("播放量", ascending=False).head(10)

    titles = df["标题"].tolist()
    views = df["播放量"].tolist()

    bar = (
        Bar()
        .add_xaxis(titles)
        .add_yaxis("播放量", views)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="Top10 视频播放量"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45))
        )
    )

    bar.render(f"static/{filename}")


# =========================
# 📈 时间趋势（折线图🔥）
# =========================
def generate_trend_line(df, filename="trend.html"):
    ensure_static_dir()

    x = df["日期"].astype(str).tolist()
    y = df["播放量"].tolist()

    line = (
        Line()
        .add_xaxis(x)
        .add_yaxis("平均播放量", y)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="播放量趋势"),
            xaxis_opts=opts.AxisOpts(type_="category", boundary_gap=False)
        )
    )

    line.render(f"static/{filename}")


# =========================
# 🏷 标签分析（平均播放量）
# =========================
def generate_tag_bar(data, filename="tag.html"):
    ensure_static_dir()

    tags = [i[0] for i in data[:20]]
    views = [i[1] for i in data[:20]]

    bar = (
        Bar()
        .add_xaxis(tags)
        .add_yaxis("平均播放量", views)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="标签表现"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45))
        )
    )

    bar.render(f"static/{filename}")


# =========================
# 📊 播放量分布直方图
# =========================
def generate_views_distribution(df, filename="views_distribution.html"):
    """
    生成播放量分布直方图
    将播放量按区间分组，展示每个区间的视频数量
    """
    ensure_static_dir()

    # 创建播放量区间分组
    df_copy = df.copy()
    df_copy['播放量_分组'] = pd.cut(
        df_copy['播放量'],
        bins=[0, 10000, 50000, 100000, 500000, 1000000, float('inf')],
        labels=['0-1万', '1-5万', '5-10万', '10-50万', '50-100万', '100万+']
    )
    
    # 统计每个分组的视频数
    distribution = df_copy['播放量_分组'].value_counts().sort_index()
    
    bar = (
        Bar()
        .add_xaxis(distribution.index.astype(str).tolist())
        .add_yaxis("视频数量", distribution.values.tolist())
        .set_global_opts(
            title_opts=opts.TitleOpts(title="播放量分布分析"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45))
        )
    )
    
    bar.render(f"static/{filename}")


# =========================
# 💬 互动指标分布
# =========================
def generate_engagement_boxplot(df, filename="engagement_boxplot.html"):
    """
    生成互动指标分布柱状图
    展示点赞率、投币率、收藏率等互动指标的统计
    """
    ensure_static_dir()

    # 计算互动指标统计
    metrics = {
        '点赞率': df['点赞率'].dropna().values.tolist()[:50],
        '投币率': df['投币率'].dropna().values.tolist()[:50],
        '收藏率': df['收藏率'].dropna().values.tolist()[:50],
    }
    
    # 计算平均值用于展示
    engagement_avg = [
        df['点赞率'].mean(),
        df['投币率'].mean(),
        df['收藏率'].mean(),
    ]
    
    bar = (
        Bar()
        .add_xaxis(['点赞率', '投币率', '收藏率'])
        .add_yaxis("平均值", [round(v, 4) if pd.notna(v) else 0 for v in engagement_avg])
        .set_global_opts(
            title_opts=opts.TitleOpts(title="互动指标分布统计"),
            yaxis_opts=opts.AxisOpts(
                axislabel_opts=opts.LabelOpts(formatter='{value:.2%}')
            )
        )
    )
    
    bar.render(f"static/{filename}")


# =========================
# 🕐 发布时间分布
# =========================
def generate_time_distribution(df, filename="time_distribution.html"):
    """
    生成发布时间分布柱状图
    按小时统计视频发布时间，找出最优发布时段
    """
    ensure_static_dir()

    # 确保发布时间列存在并转换为datetime
    if '发布时间' not in df.columns:
        return
    
    df_copy = df.copy()
    df_copy['发布时间'] = pd.to_datetime(df_copy['发布时间'], errors='coerce')
    df_copy['发布小时'] = df_copy['发布时间'].dt.hour
    
    # 按小时统计视频数量和平均播放量
    hourly_stats = df_copy.groupby('发布小时').agg({
        '播放量': ['count', 'mean']
    }).round(0)
    
    hourly_stats.columns = ['视频数', '平均播放量']
    hourly_stats = hourly_stats.fillna(0)
    
    # 创建图表
    hours = [f"{int(h):02d}:00" for h in hourly_stats.index]
    counts = hourly_stats['视频数'].astype(int).tolist()
    
    bar = (
        Bar()
        .add_xaxis(hours)
        .add_yaxis("视频数量", counts)
        .set_global_opts(
            title_opts=opts.TitleOpts(title="发布时间分布分析"),
            xaxis_opts=opts.AxisOpts(axislabel_opts=opts.LabelOpts(rotate=45))
        )
    )
    
    bar.render(f"static/{filename}")