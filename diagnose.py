"""
🔍 AI总结诊断工具 - 详细错误追踪
"""
import sys
import json
sys.path.insert(0, 'crawler_project')

from crawler_project.ai_summarizer import summarize
from crawler_project.subtitle_fetcher import get_subtitle_text

def test_ai_api_directly():
    """直接测试API调用"""
    print("\n" + "="*60)
    print("1️⃣  直接测试AI API")
    print("="*60)
    
    test_text = "这是一个关于Python编程的视频，讲解了列表、字典等数据结构的使用方法"
    
    print(f"测试文本: {test_text}")
    print("\n发送请求到SiliconFlow API...")
    
    try:
        result = summarize(test_text)
        print(f"✅ API调用成功!")
        if result:
            print(f"返回结果: {result}")
        else:
            print(f"⚠️  API返回空值")
    except Exception as e:
        print(f"❌ 异常: {e}")
        import traceback
        traceback.print_exc()

def test_subtitle_fetch(bvid):
    """详细测试字幕获取"""
    print("\n" + "="*60)
    print(f"2️⃣  获取字幕 [{bvid}]")
    print("="*60)
    
    try:
        print("正在调用 get_subtitle_text()...")
        subtitle_text = get_subtitle_text(bvid)
        
        if subtitle_text:
            print(f"✅ 获取成功，长度: {len(subtitle_text)} 字符")
            print(f"内容预览:\n{subtitle_text[:200]}...")
            return subtitle_text
        else:
            print(f"⚠️  返回空字幕（可能是无字幕视频）")
            return None
    except Exception as e:
        print(f"❌ 异常: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_full_pipeline(bvid):
    """完整流程测试"""
    print("\n" + "="*60)
    print(f"3️⃣  完整流程测试 [{bvid}]")
    print("="*60)
    
    subtitle_text = test_subtitle_fetch(bvid)
    
    if subtitle_text:
        print("\n正在调用 summarize()...")
        try:
            summary = summarize(subtitle_text[:3000])
            if summary:
                print(f"✅ AI总结成功:")
                print(f"{summary}")
            else:
                print(f"⚠️  总结为空")
        except Exception as e:
            print(f"❌ 总结异常: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    print("\n🔧 B站视频AI总结诊断工具")
    
    # 先测试API
    test_ai_api_directly()
    
    # 如果提供了BV号，测试完整流程
    if len(sys.argv) > 1:
        bvid = sys.argv[1]
        test_full_pipeline(bvid)
    else:
        print("\n\n💡 使用完整流程测试:")
        print("   python diagnose.py BV1xxx")
