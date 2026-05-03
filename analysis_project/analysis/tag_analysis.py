def split_tags(tag_str):
    if not tag_str:
        return []
    return tag_str.split(",")


def tag_frequency(df):
    result = {}

    for tags in df["标签"].dropna():
        for tag in split_tags(tags):
            result[tag] = result.get(tag, 0) + 1

    return sorted(result.items(), key=lambda x: x[1], reverse=True)


def tag_performance(df):
    result = {}

    for _, row in df.iterrows():
        tags = split_tags(row["标签"])

        for tag in tags:
            if tag not in result:
                result[tag] = {"views": [], "like_rate": []}

            result[tag]["views"].append(row["播放量"])
            result[tag]["like_rate"].append(row["点赞率"])

    output = []
    for k, v in result.items():
        output.append((
            k,
            sum(v["views"]) / len(v["views"]),
            sum(v["like_rate"]) / len(v["like_rate"])
        ))

    return sorted(output, key=lambda x: x[1], reverse=True)