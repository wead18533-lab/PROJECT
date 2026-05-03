def title_length_vs_views(df):
    df["标题长度"] = df["标题"].apply(len)

    return df.groupby("标题长度")["播放量"].mean().reset_index()


def tag_vs_views(df):
    from collections import defaultdict

    result = defaultdict(list)

    for _, row in df.iterrows():
        tags = row["标签"].split(",") if row["标签"] else []
        for tag in tags:
            result[tag].append(row["播放量"])

    return [(k, sum(v)/len(v)) for k, v in result.items()]