import jieba
from collections import Counter
from .stopwords import STOPWORDS


def extract_words(text):
    if not text:
        return []
    return jieba.lcut(text)


# ⭐ 更干净关键词
def keyword_frequency(df, top_k=30):
    words = []

    for text in df["AI总结"].dropna():
        words.extend(extract_words(text))

    words = [
        w for w in words
        if len(w) > 1 and w not in STOPWORDS
    ]

    return Counter(words).most_common(top_k)


# ⭐ 高价值关键词（重点！！）
def keyword_with_views(df):
    result = {}

    for _, row in df.iterrows():
        words = extract_words(row["AI总结"])

        for w in words:
            if len(w) <= 1 or w in STOPWORDS:
                continue

            if w not in result:
                result[w] = {"views": [], "count": 0}

            result[w]["views"].append(row["播放量"])
            result[w]["count"] += 1

    output = []
    for k, v in result.items():
        avg_view = sum(v["views"]) / len(v["views"])
        output.append((k, v["count"], avg_view))

    return sorted(output, key=lambda x: x[2], reverse=True)[:30]