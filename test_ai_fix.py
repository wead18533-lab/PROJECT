"""
🧪 测试AI总结优化效果
"""
import sys
sys.path.insert(0, 'crawler_project')

from crawler_project.ai_summarizer import summarize

def test_empty_content():
    """测试空内容处理"""
    print("\n" + "="*50)
    print("🧪 测试空内容处理")
    print("="*50)

    test_cases = [
        ("", "空字符串"),
        ("   ", "只有空格"),
        ("\n\t  \n", "只有空白字符"),
        ("很抱歉，您还没有提供具体的文本......", "API的默认回复"),
        ("正常内容测试", "正常内容")
    ]

    for content, desc in test_cases:
        print(f"\n测试: {desc}")
        print(f"输入: '{content}'")

        result = summarize(content)
        print(f"输出: '{result}'")

        if not result:
            print("✅ 正确跳过AI总结")
        else:
            print("⚠️  生成了总结")

if __name__ == "__main__":
    test_empty_content()
    print("\n✅ 测试完成")