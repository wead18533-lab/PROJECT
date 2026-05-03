"""
🧪 测试新的分析功能
"""
import sys
import os
sys.path.insert(0, 'analysis_project')

# 设置Flask应用上下文
os.environ['FLASK_ENV'] = 'testing'

from analysis_project.main import app
import json

def test_overview_api():
    """测试总览API"""
    print("\n" + "="*50)
    print("🧪 测试总览API")
    print("="*50)

    with app.test_client() as client:
        response = client.get('/analysis/overview')
        if response.status_code == 200:
            data = json.loads(response.data)
            print("✅ 总览API正常")
            print(f"   总视频数: {data.get('total_videos', 'N/A')}")
            print(f"   平均播放量: {data.get('avg_views', 'N/A')}")
            print(f"   爆款占比: {data.get('hot_ratio', 'N/A')}")
            print(f"   AI总结覆盖: {data.get('ai_coverage', 'N/A')}")
        else:
            print(f"❌ 总览API失败: {response.status_code}")

def test_keywords_api():
    """测试关键词API"""
    print("\n" + "="*50)
    print("🧪 测试关键词API")
    print("="*50)

    with app.test_client() as client:
        response = client.get('/analysis/keywords')
        if response.status_code == 200:
            data = json.loads(response.data)
            print("✅ 关键词API正常")
            freq_count = len(data.get('frequency', []))
            value_count = len(data.get('high_value', []))
            print(f"   关键词频率: {freq_count}个")
            print(f"   高价值关键词: {value_count}个")
        else:
            print(f"❌ 关键词API失败: {response.status_code}")

def test_hot_analysis_api():
    """测试爆款分析API"""
    print("\n" + "="*50)
    print("🧪 测试爆款分析API")
    print("="*50)

    with app.test_client() as client:
        response = client.get('/analysis/hot-analysis')
        if response.status_code == 200:
            data = json.loads(response.data)
            print("✅ 爆款分析API正常")
            print(f"   Top10视频: {len(data.get('top10_videos', []))}个")
            print(f"   爆款视频数: {data.get('hot_video_count', 'N/A')}")
            print(f"   爆款平均播放: {data.get('avg_hot_views', 'N/A')}")
        else:
            print(f"❌ 爆款分析API失败: {response.status_code}")

if __name__ == "__main__":
    print("🚀 开始测试新的分析功能")

    test_overview_api()
    test_keywords_api()
    test_hot_analysis_api()

    print("\n✅ 测试完成")
    print("\n💡 现在可以运行: python -m analysis_project.main")
    print("   然后在浏览器中打开 http://localhost:5000 查看新界面")