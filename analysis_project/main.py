from flask import Flask, render_template, request, jsonify
import sys
import os

# 添加爬虫项目到路径，以便导入db模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'crawler_project'))

from visualization import (
    generate_bar,
    generate_top_videos_bar,
    generate_trend_line,
    generate_tag_bar,
    generate_views_distribution,           # 新增：播放量分布
    generate_engagement_boxplot,           # 新增：互动指标分布
    generate_time_distribution             # 新增：发布时间分布
)
from author_visualization import (
    generate_author_rank,
    generate_author_videos_count,
    generate_author_engagement,
    generate_author_performance_scatter
)
from analysis import *
from analysis.content_analysis import *
from analysis.insight_analysis import *
from analysis.deep_analysis import analyze_top10_views, analyze_top100_coins
from analysis.author_analysis import (
    author_statistics,
    author_engagement_analysis,
    author_content_analysis,
    author_comparison
)

# 初始化数据库字段
try:
    from db import ensure_author_columns
    print("🔧 初始化数据库字段...")
    ensure_author_columns()
except Exception as e:
    print(f"⚠️  数据库初始化警告: {e}")

app = Flask(__name__)


# =========================
# 🔍 搜索接口
# =========================
@app.route("/search")
def search():
    keyword = request.args.get("keyword", "")

    df = load_data()

    if not keyword:
        result = df
    else:
        result = df[df["标题"].str.contains(keyword, na=False)]

    data = result[["标题", "播放量", "点赞数", "AI总结"]].head(50)

    return jsonify(data.to_dict(orient="records"))


# =========================
# 🏠 首页（生成所有图表🔥）
# =========================
@app.route("/")
def index():
    df = load_data()

    df = add_metrics(df)
    df = preprocess_time(df)

    # 关键词频率分析
    keyword_data = keyword_frequency(df)
    generate_bar(keyword_data)

    # 🔥 高价值关键词分析
    kw_view = keyword_with_views(df)
    generate_bar(kw_view, "keyword_value.html")

    # 🎥 Top10爆款视频
    generate_top_videos_bar(df)

    # 📈 时间趋势分析
    trend_df = daily_stats(df)
    generate_trend_line(trend_df)

    # 🏷️ 标签分析
    tag_data = tag_performance(df)
    generate_tag_bar(tag_data)

    # 📝 标题长度分析
    title_data = title_length_analysis(df)
    generate_bar(title_data, "title.html")

    # 📊 播放量分布 - 新增
    generate_views_distribution(df)

    # 💬 互动指标分布 - 新增
    generate_engagement_boxplot(df)

    # 🕐 发布时间分布 - 新增
    generate_time_distribution(df)

    # 👥 作者分析 - 新增
    author_stats = author_statistics(df)
    if author_stats is not None:
        generate_author_rank(author_stats, "author_rank.html")
        generate_author_videos_count(author_stats, "author_videos_count.html")
    
    author_eng = author_engagement_analysis(df)
    if author_eng is not None:
        generate_author_engagement(author_eng, "author_engagement.html")
    
    generate_author_performance_scatter(df, "author_performance.html")

    return render_template("dashboard.html")

# =========================
# 📊 总览数据
# =========================
@app.route("/analysis/overview")
def overview():
    df = load_data()
    df = add_metrics(df)

    # 基础统计
    total_videos = len(df)
    avg_views = int(df["播放量"].mean())
    hot_videos = len(df[df["播放量"] > 1000000])
    # 计算热门视频比例 (%)
    hot_ratio = f"{(hot_videos / total_videos * 100):.1f}%" if total_videos > 0 else "0%"

    # AI总结覆盖率
    ai_summary_count = len(df[df["AI总结"].notna() & (df["AI总结"] != "")])
    # 计算AI覆盖率 (%)
    ai_coverage = f"{(ai_summary_count / total_videos * 100):.1f}%" if total_videos > 0 else "0%"

    # 互动指标统计 - 正确格式化为百分比
    avg_like_rate = df["点赞率"].mean()
    avg_coin_rate = df["投币率"].mean()
    avg_fav_rate = df["收藏率"].mean()
    avg_quality = round(df["质量分"].mean(), 3) if pd.notna(df["质量分"].mean()) else 0.0

    # 播放量统计
    median_views = int(df["播放量"].median())
    max_views = int(df["播放量"].max())
    
    # 计算平均互动率
    avg_engagement_rate = f"{((avg_like_rate + avg_coin_rate + avg_fav_rate) / 3 * 100):.2f}%" if pd.notna(avg_like_rate) else "0%"

    # 时间范围
    if "发布时间" in df.columns:
        df["发布时间"] = pd.to_datetime(df["发布时间"], errors='coerce')
        date_range = f"{df['发布时间'].min().strftime('%Y-%m-%d')} 至 {df['发布时间'].max().strftime('%Y-%m-%d')}"
    else:
        date_range = "未知"

    stats = {
        "total_videos": total_videos,                    # 总视频数
        "avg_views": f"{avg_views:,}",                   # 平均播放量
        "hot_ratio": hot_ratio,                          # 热门视频比例
        "hot_video_count": hot_videos,                   # 爆款视频数
        "ai_coverage": ai_coverage,                      # AI覆盖率
        "avg_like_rate": f"{avg_like_rate:.2%}",        # 平均点赞率
        "avg_coin_rate": f"{avg_coin_rate:.2%}",        # 平均投币率
        "avg_fav_rate": f"{avg_fav_rate:.2%}",          # 平均收藏率
        "avg_quality": avg_quality,                      # 平均质量分
        "avg_engagement_rate": avg_engagement_rate,     # 平均互动率
        "median_views": f"{median_views:,}",            # 中位数播放量
        "max_views": f"{max_views:,}",                  # 最大播放量
        "date_range": date_range                        # 数据时间范围
    }

    return jsonify(stats)


# =========================
# 🔥 爆款视频
# =========================
@app.route("/analysis/hot")
def hot():
    df = load_data()
    df = add_metrics(df)

    data = top_videos(df)

    return jsonify(data.to_dict(orient="records"))


# =========================
# 🏷 标签分析
# =========================
@app.route("/analysis/tag")
def tag():
    df = load_data()
    df = add_metrics(df)

    data = tag_performance(df)

    return jsonify(data)


# =========================
# 📈 时间趋势
# =========================
@app.route("/analysis/trend")
def trend():
    df = load_data()
    df = preprocess_time(df)

    trend_data = daily_stats(df)

    return jsonify(trend_data.to_dict(orient="records"))

@app.route("/analysis/insight")
def insight():
    df = load_data()
    df = add_metrics(df)

    data = generate_insight(df)

    return jsonify(data)


# =========================
# 📊 关键词详细分析
# =========================
@app.route("/analysis/keywords")
def keywords():
    df = load_data()

    # 关键词频率
    keyword_freq = keyword_frequency(df)

    # 高价值关键词
    keyword_value = keyword_with_views(df)

    return jsonify({
        "frequency": keyword_freq[:20],
        "high_value": keyword_value[:15]
    })


# =========================
# 🔥 爆款视频详细分析
# =========================
@app.route("/analysis/hot-analysis")
def hot_analysis():
    df = load_data()
    df = add_metrics(df)

    # Top10爆款视频
    top10 = top_videos(df)

    # 爆款特征分析
    hot_videos = df[df["播放量"] > 1000000]

    # 计算爆款比例
    hot_ratio = f"{(len(hot_videos) / len(df) * 100):.2f}%" if len(df) > 0 else "0%"
    
    # 计算平均热门视频点赞数
    avg_hot_likes = hot_videos["点赞数"].mean() if len(hot_videos) > 0 else 0
    
    # 计算平均热门视频质量分
    avg_hot_quality = round(hot_videos["质量分"].mean(), 3) if len(hot_videos) > 0 and pd.notna(hot_videos["质量分"].mean()) else 0.0

    analysis = {
        "top10_videos": top10.to_dict(orient="records"),
        "hot_video_count": len(hot_videos),                                # 爆款视频数
        "avg_hot_views": int(hot_videos["播放量"].mean()) if len(hot_videos) > 0 else 0,  # 平均爆款播放量
        "avg_hot_likes": int(avg_hot_likes),                               # 平均爆款点赞数
        "avg_hot_quality": avg_hot_quality,                                # 平均爆款质量分
        "hot_video_ratio": hot_ratio                                       # 爆款比例
    }

    return jsonify(analysis)


# =========================
# 📊 内容质量分析
# =========================
@app.route("/analysis/quality")
def quality():
    df = load_data()
    df = add_metrics(df)

    # 质量分统计
    avg_quality = round(df["质量分"].mean(), 3) if pd.notna(df["质量分"].mean()) else 0.0
    median_quality = round(df["质量分"].median(), 3) if pd.notna(df["质量分"].median()) else 0.0
    max_quality = round(df["质量分"].max(), 3) if pd.notna(df["质量分"].max()) else 0.0
    
    quality_stats = {
        "avg_quality": avg_quality,           # 平均质量分
        "median_quality": median_quality,     # 中位数质量分
        "max_quality": max_quality,           # 最高质量分
        "quality_distribution": {
            "high": len(df[df["质量分"] > 0.3]),     # 高质量视频数
            "medium": len(df[(df["质量分"] >= 0.1) & (df["质量分"] <= 0.3)]),  # 中等质量视频数
            "low": len(df[df["质量分"] < 0.1])       # 低质量视频数
        }
    }

    return jsonify(quality_stats)


# =========================
# 🕐 发布时间策略分析
# =========================
@app.route("/analysis/publish-time")
def publish_time():
    df = load_data()
    df = preprocess_time(df)

    # 按小时分析
    df["小时"] = pd.to_datetime(df["发布时间"], errors='coerce').dt.hour
    hourly_stats = df.groupby("小时").agg({
        "播放量": "mean",
        "点赞数": "mean",
        "质量分": "mean"
    }).round(2)

    # 最佳发布时间
    best_hour = hourly_stats["播放量"].idxmax()
    best_views = int(hourly_stats.loc[best_hour, "播放量"])

    return jsonify({
        "hourly_stats": hourly_stats.to_dict(),
        "best_publish_hour": int(best_hour),
        "best_hour_views": best_views,
        "recommendation": f"建议在{best_hour:02d}:00左右发布视频，平均播放量可达{best_views:,}"
    })


# =========================
# 📝 标题优化建议
# =========================
@app.route("/analysis/title-optimization")
def title_optimization():
    df = load_data()

    # 标题长度分析
    df["标题长度"] = df["标题"].str.len()
    length_stats = df.groupby(pd.cut(df["标题长度"],
                                   bins=[0, 10, 20, 30, 40, 50, float('inf')],
                                   labels=['<10', '10-20', '20-30', '30-40', '40-50', '50+']))["播放量"].mean()

    # 最成功的标题特征
    top_titles = df.nlargest(10, "播放量")[["标题", "播放量"]]

    # 标题关键词分析
    title_words = []
    for title in df["标题"].head(100):  # 分析前100个标题
        title_words.extend(title.split())

    from collections import Counter
    common_words = Counter(title_words).most_common(20)

    return jsonify({
        "length_analysis": length_stats.to_dict(),
        "optimal_length": "20-30",
        "top_titles": top_titles.to_dict(orient="records"),
        "common_title_words": common_words
    })


# =========================
# 👥 作者分析
# =========================

@app.route("/analysis/authors")
def authors():
    """
    获取作者统计数据
    返回TOP20作者的视频数、总播放量、平均播放量等
    """
    df = load_data()
    author_stats = author_statistics(df)
    
    if author_stats is None:
        return jsonify({"error": "没有作者数据"}), 404
    
    return jsonify(author_stats.to_dict(orient="index"))


@app.route("/analysis/authors/engagement")
def authors_engagement():
    """
    获取作者互动分析
    返回作者的各项互动率
    """
    df = load_data()
    author_eng = author_engagement_analysis(df)
    
    if author_eng is None:
        return jsonify({"error": "没有作者数据"}), 404
    
    return jsonify(author_eng.to_dict(orient="index"))


@app.route("/analysis/authors/<author_name>")
def author_detail(author_name):
    """
    获取某个作者的详细分析
    分析：为什么这个作者的视频火
    - 标签特征
    - 标题特征
    - 发布频率
    - 互动率
    - 最高播放量视频
    """
    df = load_data()
    result = author_content_analysis(df, author_name)
    
    if "error" in result:
        return jsonify(result), 404
    
    return jsonify(result)


@app.route("/analysis/authors/compare", methods=["GET", "POST"])
def author_compare():
    """
    对比两位作者的数据表现
    """
    if request.method == "POST":
        data = request.get_json()
        author1 = data.get("author1")
        author2 = data.get("author2")
    else:
        author1 = request.args.get("author1")
        author2 = request.args.get("author2")
    
    if not author1 or not author2:
        return jsonify({"error": "请提供两位作者的名称"}), 400
    
    df = load_data()
    result = author_comparison(df, author1, author2)
    
    if "error" in result:
        return jsonify(result), 404
    
    return jsonify(result)


@app.route("/analysis/authors/charts")
def author_charts():
    """
    生成作者分析的所有图表
    """
    df = load_data()
    
    # 生成作者统计数据
    author_stats = author_statistics(df)
    if author_stats is not None:
        generate_author_rank(author_stats, "author_rank.html")
        generate_author_videos_count(author_stats, "author_videos_count.html")
    
    # 生成作者互动分析
    author_eng = author_engagement_analysis(df)
    if author_eng is not None:
        generate_author_engagement(author_eng, "author_engagement.html")
    
    # 生成作者表现散点图
    generate_author_performance_scatter(df, "author_performance.html")
    
    return jsonify({
        "status": "success",
        "message": "作者分析图表已生成",
        "charts": [
            "author_rank.html",
            "author_videos_count.html",
            "author_engagement.html",
            "author_performance.html"
        ]
    })


# =========================
# 🎯 深度分析：播放量前10视频详细拆解
# =========================
@app.route("/analysis/deep/top10-views")
def deep_top10_views():
    """
    分析播放量前10的视频：
    - 计算每个视频的转化率（点赞率/投币率/转发率）
    - 分析为什么火
    - 总结共同特征和成功公式
    """
    try:
        result = analyze_top10_views()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================
# 💎 深度分析：投币数前100视频特征分析
# =========================
@app.route("/analysis/deep/top100-coins")
def deep_top100_coins():
    """
    分析投币数前100的视频，回答：怎样的视频数据才好？
    - 数据特征统计（投币数/播放量/转化率分布）
    - 标签特征分析
    - 标题特征分析
    - 优质视频定义（6个关键指标）
    """
    try:
        result = analyze_top100_coins()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================
# 🎯 深度分析页面
# =========================
@app.route("/deep-analysis")
def deep_analysis_page():
    """
    显示深度分析页面：播放量前10和投币数前100
    """
    return render_template("deep_analysis.html")


# =========================
# 🚀 启动
# =========================
if __name__ == "__main__":
    app.run(debug=False)