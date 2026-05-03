import re
import random
import requests
from bilibili_fetcher import fetch_tags
from config import HEADERS

from subtitle_fetcher import get_subtitle_text
from ai_summarizer import summarize


def clean_html(text):
    return re.sub(r'<.*?>', '', text)


def fetch_detail(bvid):
    url = "https://api.bilibili.com/x/web-interface/view"
    resp = requests.get(url, headers=HEADERS, params={"bvid": bvid}, timeout=10)

    if resp.status_code != 200:
        return {}

    return resp.json().get("data", {})


def parse_video(video, source="未知", keyword=""):
    bvid = video.get("bvid")

    if not bvid:
        return None

    play = video.get("play", 0)
    like = video.get("like", 0)

    # ===== 是否需要详情 =====
    need_detail = (
        "stat" not in video or
        video.get("coin") is None
    )

    detail = {}
    stat = {}

    if need_detail:
        detail = fetch_detail(bvid)
        stat = detail.get("stat", {})
    else:
        stat = video.get("stat", {})

    # ===== 数据提取 =====
    final_play = stat.get("view", play)
    final_like = stat.get("like", like)
    final_coin = stat.get("coin", 0)
    final_fav = stat.get("favorite", 0)
    final_share = stat.get("share", 0)

    # ===== 标签 =====
    if random.random() < 0.3:
        tags = ",".join(fetch_tags(bvid))
    else:
        tags = ""

    # ===== 简介 =====
    desc = detail.get("desc", "") if detail else ""

    # =========================
    # 🔥 字幕 + AI总结（优化逻辑）
    # =========================
    ai_summary = ""

    try:
        subtitle_text = get_subtitle_text(bvid)

        # ✅ 只有当有实际内容时才调用AI总结
        content_to_summarize = ""
        if subtitle_text and subtitle_text.strip():
            content_to_summarize = subtitle_text[:3000]
        elif desc and desc.strip():
            content_to_summarize = desc[:3000]

        # 🔍 如果有内容就总结，没有就跳过
        if content_to_summarize:
            ai_summary = summarize(content_to_summarize)
        else:
            # 无内容可用，跳过AI总结
            ai_summary = ""

    except Exception as e:
        print(f"⚠️  AI总结异常 [{bvid}]: {e}")
        ai_summary = ""

    # =========================
    # 发布时间
    # =========================
    pub_ts = video.get("pubdate") or video.get("created")

    if not pub_ts and detail:
        pub_ts = detail.get("pubdate") or detail.get("ctime")

    # ===== 作者信息 =====
    author_name = ""
    author_id = ""
    
    # 从video数据中获取owner信息
    if "owner" in video:
        author_name = video["owner"].get("name", "")
        author_id = str(video["owner"].get("mid", ""))
    elif "owner" in detail:
        author_name = detail["owner"].get("name", "")
        author_id = str(detail["owner"].get("mid", ""))

    return {
        "视频ID": bvid,
        "标题": clean_html(video.get("title", "")),
        "视频链接": f"https://www.bilibili.com/video/{bvid}",

        "播放量": final_play,
        "点赞数": final_like,
        "投币数": final_coin,
        "收藏数": final_fav,
        "转发数": final_share,

        "标签": tags,
        "简介": desc,

        "来源": source,
        "抓取关键词": keyword,

        "AI总结": ai_summary,
        "pubdate": pub_ts,
        
        "作者": author_name,
        "作者ID": author_id
    }