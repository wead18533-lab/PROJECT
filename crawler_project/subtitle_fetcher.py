import requests
from config import HEADERS


def get_subtitle_text(bvid):
    try:
        # =========================
        # 1️⃣ 获取详情（包含cid）
        # =========================
        view_url = "https://api.bilibili.com/x/web-interface/view"
        resp = requests.get(view_url, headers=HEADERS, params={"bvid": bvid}, timeout=10)

        if resp.status_code != 200:
            return ""

        data = resp.json().get("data", {})
        pages = data.get("pages", [])

        if not pages:
            return ""

        cid = pages[0]["cid"]

        # =========================
        # 2️⃣ 方法A：player接口
        # =========================
        subtitle_url = ""

        try:
            player_url = "https://api.bilibili.com/x/player/v2"
            resp = requests.get(
                player_url,
                headers=HEADERS,
                params={"bvid": bvid, "cid": cid},
                timeout=10
            )

            subtitles = resp.json().get("data", {}).get("subtitle", {}).get("subtitles", [])

            if subtitles:
                subtitle_url = subtitles[0]["subtitle_url"]

        except:
            pass

        # =========================
        # 3️⃣ 方法B：view接口兜底
        # =========================
        if not subtitle_url:
            subtitle = data.get("subtitle", {})
            subtitles = subtitle.get("list", [])

            if subtitles:
                subtitle_url = subtitles[0].get("subtitle_url", "")

        # =========================
        # 4️⃣ 没字幕
        # =========================
        if not subtitle_url:
            return ""

        # =========================
        # 5️⃣ 获取字幕内容
        # =========================
        if subtitle_url.startswith("//"):
            subtitle_url = "https:" + subtitle_url

        resp = requests.get(subtitle_url, timeout=10)

        if resp.status_code != 200:
            return ""

        body = resp.json().get("body", [])

        texts = [item.get("content", "") for item in body]

        return " ".join(texts)

    except Exception as e:
        print("❌ 字幕获取失败:", e)
        return ""