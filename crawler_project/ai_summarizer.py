import requests

API_KEY = "sk-rsbgvywuxwjeaafhpcwjeflsnqnigtspbfxaefuafiwmzoxe"
BASE_URL = "https://api.siliconflow.cn/v1/chat/completions"


def summarize(text):
    if not text or not text.strip():
        return ""

    prompt = f"请总结以下视频内容（100字以内）：\n{text[:2000]}"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "Pro/deepseek-ai/DeepSeek-V3.1-Terminus",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5
    }

    try:
        resp = requests.post(
            BASE_URL,
            headers=headers,
            json=data,
            timeout=30
        )

        if resp.status_code != 200:
            print("❌ API错误:", resp.text)
            return ""

        result = resp.json()

        return result["choices"][0]["message"]["content"]

    except Exception as e:
        print("❌ AI总结失败:", e)
        return ""