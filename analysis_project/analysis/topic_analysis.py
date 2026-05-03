def classify_topic(text):
    if not text:
        return "其他"

    if "赚钱" in text or "变现" in text:
        return "AI变现"
    elif "教程" in text or "怎么做" in text:
        return "AI教程"
    elif "原理" in text or "模型" in text:
        return "AI技术"
    elif "趋势" in text:
        return "AI趋势"
    else:
        return "其他"


def add_topic(df):
    df["主题"] = df["AI总结"].apply(classify_topic)
    return df


def topic_distribution(df):
    return df["主题"].value_counts()