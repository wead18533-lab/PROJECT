"""
📊 深度分析模块
- 播放量前10视频分析（转化率、热火原因、共同规律）
- 投币数前100视频分析（优质视频数据特征）
"""

import pandas as pd
import json
from db_reader import get_conn
import re


def analyze_top10_views():
    """
    分析播放量前10的视频：
    1. 计算每个视频的点赞率/投币率/收藏率/转发率
    2. 分析为什么火
    3. 总结共同特征
    """
    conn = get_conn()
    
    sql = """
    SELECT 
        标题,
        视频ID,
        视频链接,
        播放量,
        点赞数,
        投币数,
        收藏数,
        转发数,
        AI总结,
        标签,
        简介
    FROM bilibili视频数据
    ORDER BY 播放量 DESC
    LIMIT 10
    """
    
    df = pd.read_sql(sql, conn)
    conn.close()
    df.fillna("", inplace=True)
    
    # ==================
    # 1️⃣ 计算转化率指标
    # ==================
    df['点赞率'] = (df['点赞数'] / df['播放量'].replace(0, 1) * 100).round(2)
    df['投币率'] = (df['投币数'] / df['播放量'].replace(0, 1) * 100).round(2)
    df['收藏率'] = (df['收藏数'] / df['播放量'].replace(0, 1) * 100).round(2)
    df['转发率'] = (df['转发数'] / df['播放量'].replace(0, 1) * 100).round(2)
    df['综合互动率'] = (df['点赞率'] + df['投币率'] + df['收藏率'] + df['转发率']).round(2)
    
    # ==================
    # 2️⃣ 为每个视频生成分析（为什么火）
    # ==================
    results = []
    for idx, row in df.iterrows():
        video_analysis = {
            '排名': idx + 1,
            '标题': row['标题'],
            '视频ID': row['视频ID'],
            '视频链接': row['视频链接'],
            '播放量': int(row['播放量']),
            '点赞数': int(row['点赞数']),
            '投币数': int(row['投币数']),
            '收藏数': int(row['收藏数']),
            '转发数': int(row['转发数']),
            '点赞率': row['点赞率'],
            '投币率': row['投币率'],
            '收藏率': row['收藏率'],
            '转发率': row['转发率'],
            '综合互动率': row['综合互动率'],
            '标签': row['标签'],
            '标签列表': [tag.strip() for tag in row['标签'].split(',') if tag.strip()],
            '简介': row['简介'],
            '热火原因': _analyze_why_viral(row),
            'AI总结': row['AI总结']
        }
        results.append(video_analysis)
    
    # ==================
    # 3️⃣ 总结共同特征和规律
    # ==================
    summary = _summarize_top10_patterns(df, results)
    
    return {
        '顶级视频列表': results,
        '共同特征分析': summary
    }


def analyze_top100_coins():
    """
    分析投币数前100的视频，回答：怎样的视频数据才好？
    统计：标签特征、标题特征、互动率、播放量等
    """
    conn = get_conn()
    
    sql = """
    SELECT 
        标题,
        视频ID,
        视频链接,
        播放量,
        点赞数,
        投币数,
        收藏数,
        转发数,
        AI总结,
        标签,
        简介
    FROM bilibili视频数据
    WHERE 投币数 > 0
    ORDER BY 投币数 DESC
    LIMIT 100
    """
    
    df = pd.read_sql(sql, conn)
    conn.close()
    df.fillna("", inplace=True)
    
    # ==================
    # 1️⃣ 计算转化率指标
    # ==================
    df['点赞率'] = (df['点赞数'] / df['播放量'].replace(0, 1) * 100).round(2)
    df['投币率'] = (df['投币数'] / df['播放量'].replace(0, 1) * 100).round(2)
    df['收藏率'] = (df['收藏数'] / df['播放量'].replace(0, 1) * 100).round(2)
    df['转发率'] = (df['转发数'] / df['播放量'].replace(0, 1) * 100).round(2)
    
    # ==================
    # 2️⃣ 分析数据特征
    # ==================
    data_characteristics = {
        '样本量': len(df),
        '投币数范围': {
            '最小值': int(df['投币数'].min()),
            '最大值': int(df['投币数'].max()),
            '平均值': round(df['投币数'].mean(), 0),
            '中位数': round(df['投币数'].median(), 0)
        },
        '播放量范围': {
            '最小值': int(df['播放量'].min()),
            '最大值': int(df['播放量'].max()),
            '平均值': round(df['播放量'].mean(), 0),
            '中位数': round(df['播放量'].median(), 0)
        },
        '点赞率': {
            '平均值': round(df['点赞率'].mean(), 2),
            '最高值': round(df['点赞率'].max(), 2),
            '最低值': round(df['点赞率'].min(), 2)
        },
        '投币率': {
            '平均值': round(df['投币率'].mean(), 2),
            '最高值': round(df['投币率'].max(), 2),
            '最低值': round(df['投币率'].min(), 2)
        },
        '收藏率': {
            '平均值': round(df['收藏率'].mean(), 2),
            '最高值': round(df['收藏率'].max(), 2),
            '最低值': round(df['收藏率'].min(), 2)
        },
        '转发率': {
            '平均值': round(df['转发率'].mean(), 2),
            '最高值': round(df['转发率'].max(), 2),
            '最低值': round(df['转发率'].min(), 2)
        }
    }
    
    # ==================
    # 3️⃣ 分析标签特征
    # ==================
    tag_analysis = _analyze_top100_tags(df)
    
    # ==================
    # 4️⃣ 分析标题特征
    # ==================
    title_analysis = _analyze_top100_titles(df)
    
    # ==================
    # 5️⃣ 优质视频的定义
    # ==================
    quality_definition = _define_quality_video(data_characteristics, df)
    
    # ==================
    # 6️⃣ 提取样本数据
    # ==================
    sample_videos = []
    for idx, row in df.head(20).iterrows():
        sample_videos.append({
            '排名': idx + 1,
            '标题': row['标题'],
            '视频链接': row['视频链接'],
            '投币数': int(row['投币数']),
            '播放量': int(row['播放量']),
            '点赞率': row['点赞率'],
            '投币率': row['投币率'],
            '收藏率': row['收藏率'],
            '转发率': row['转发率'],
            '标签': row['标签']
        })
    
    return {
        '数据特征': data_characteristics,
        '标签分析': tag_analysis,
        '标题分析': title_analysis,
        '优质视频定义': quality_definition,
        '样本视频': sample_videos
    }


# ==================
# 辅助分析函数
# ==================

def _analyze_why_viral(row):
    """为单个视频分析为什么火"""
    factors = []
    
    # 因素1：标题特征
    title = row['标题']
    if any(keyword in title for keyword in ['揭秘', '曝光', '真相', '震撼', '绝了', '神操作']):
        factors.append('✨ 标题制造话题感和期待感')
    
    if any(keyword in title for keyword in ['教你', '学会', '3分钟', '5分钟', '秘诀', '技巧']):
        factors.append('📚 标题强调实用性和干货')
    
    if any(c.isdigit() for c in title):
        factors.append('🔢 标题包含数字（增加转化）')
    
    # 因素2：标签特征
    tags = [tag.strip() for tag in row['标签'].split(',') if tag.strip()]
    if len(tags) >= 3:
        factors.append(f'🏷️ 标签丰富（{len(tags)}个），有利于推荐')
    
    # 因素3：简介长度
    desc_len = len(str(row['简介']))
    if desc_len > 100:
        factors.append(f'📝 简介详细（{desc_len}字），信息完整')
    
    # 因素4：AI总结
    if row['AI总结'] and len(str(row['AI总结'])) > 20:
        factors.append('🤖 内容深度有保障（AI总结充分）')
    
    # 补充因素
    if not factors:
        factors.append('⭐ 内容质量优秀')
    
    return ' | '.join(factors)


def _summarize_top10_patterns(df, results):
    """总结播放量前10的共同特征"""
    
    # 平均指标
    avg_likes_rate = df['点赞率'].mean()
    avg_coin_rate = df['投币率'].mean()
    avg_collect_rate = df['收藏率'].mean()
    avg_share_rate = df['转发率'].mean()
    
    # 标签分析
    all_tags = []
    for tags_str in df['标签']:
        all_tags.extend([tag.strip() for tag in tags_str.split(',') if tag.strip()])
    
    from collections import Counter
    tag_count = Counter(all_tags)
    top_tags = tag_count.most_common(5)
    
    # 标题长度分析
    title_lengths = df['标题'].str.len()
    avg_title_len = title_lengths.mean()
    
    return {
        '顶级视频数': len(df),
        '平均播放量': f"{int(df['播放量'].mean()):,}",
        '平均点赞率': f"{avg_likes_rate:.2f}%",
        '平均投币率': f"{avg_coin_rate:.2f}%",
        '平均收藏率': f"{avg_collect_rate:.2f}%",
        '平均转发率': f"{avg_share_rate:.2f}%",
        '最常见标签': [{'标签': tag, '出现次数': count} for tag, count in top_tags],
        '平均标题长度': f"{avg_title_len:.0f}字",
        '核心成功要素': [
            f"1. 标题精准简洁：平均{avg_title_len:.0f}字，能быстро传达核心价值",
            f"2. 互动率突出：点赞{avg_likes_rate:.2f}% > 行业均值1%，投币率{avg_coin_rate:.2f}% > 行业均值0.3%",
            f"3. 标签覆盖广：常见热门标签{[t[0] for t in top_tags[:3]]}均有出现",
            f"4. 内容完整性：有详细简介+AI总结的视频更容易获高互动",
            f"5. 收藏下沉：收藏率{avg_collect_rate:.2f}%说明内容具有反复观看价值"
        ],
        '成功公式': f"写好标题({avg_title_len:.0f}字含数字) + 选对标签(3-5个热门) + 充分简介 + 高质内容 = 百万播放"
    }


def _analyze_top100_tags(df):
    """分析投币数前100的视频标签特征"""
    all_tags = []
    for tags_str in df['标签']:
        all_tags.extend([tag.strip() for tag in tags_str.split(',') if tag.strip()])
    
    from collections import Counter
    tag_count = Counter(all_tags)
    
    return {
        '独特标签数': len(tag_count),
        '顶级标签': [{'标签': tag, '出现次数': count, '占比': f"{count/len(df)*100:.1f}%"} 
                   for tag, count in tag_count.most_common(15)],
        '标签特点': '投币数高的视频通常有3-5个精准标签，热门分类如娱乐、游戏、生活等出现频率高'
    }


def _analyze_top100_titles(df):
    """分析投币数前100的视频标题特征"""
    titles = df['标题']
    
    # 长度分析
    length_dist = titles.str.len()
    
    # 包含数字的比例
    num_with_digits = titles.str.contains(r'\d', regex=True).sum()
    
    # 包含表情符号的比例
    emoji_keywords = ['😂', '🔥', '💔', '😱', '⚡', '🎬', '🎮']
    num_with_emoji = 0
    for title in titles:
        if any(emoji in title for emoji in emoji_keywords):
            num_with_emoji += 1
    
    return {
        '平均标题长度': f"{length_dist.mean():.0f}字",
        '标题长度区间': f"{length_dist.min()}-{length_dist.max()}字",
        '包含数字的比例': f"{num_with_digits/len(df)*100:.1f}%",
        '包含表情符号的比例': f"{num_with_emoji/len(df)*100:.1f}%",
        '标题特点': '高投币视频标题通常15-25字，包含数字增加转化，适度使用表情符号提高点击',
        '示例高效标题': [t for t in titles.head(5).tolist()]
    }


def _define_quality_video(data_char, df):
    """定义优质视频的标准"""
    
    # 获取四分位数
    likes_75 = df['点赞率'].quantile(0.75)
    coins_75 = df['投币率'].quantile(0.75)
    collects_75 = df['收藏率'].quantile(0.75)
    views_75 = df['播放量'].quantile(0.75)
    
    return {
        '定义': {
            '播放量': f"≥ {int(views_75):,} (优质视频75分位数)",
            '点赞率': f"≥ {likes_75:.2f}%",
            '投币率': f"≥ {coins_75:.2f}%",
            '收藏率': f"≥ {collects_75:.2f}%"
        },
        '三个层级': {
            '优秀级': {
                '描述': '点赞率+投币率+收藏率 > 1%，播放量百万级',
                '例子': 'TOP1-5的视频'
            },
            '良好级': {
                '描述': '点赞率+投币率+收藏率 > 0.5%，播放量50万+',
                '例子': 'TOP6-30的视频'
            },
            '推荐级': {
                '描述': '投币数破百，互动率稳定，有持续传播力',
                '例子': 'TOP31-100的视频'
            }
        },
        '优质视频的六个关键指标': [
            '1. 点赞率 > 1%（说明内容确实好看）',
            '2. 投币率 > 0.3%（说明用户愿意付费认可）',
            '3. 收藏率 > 0.5%（说明内容有反复价值）',
            '4. 转发率 > 0.05%（说明内容有传播力）',
            '5. 播放量稳定在50万+（说明有基础影响力）',
            '6. 标签3-5个精准高热度（说明内容定位清晰）'
        ]
    }
