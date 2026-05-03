#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试deep_analysis模块"""
import sys
import os

# 进入analysis_project目录
os.chdir('analysis_project')
sys.path.insert(0, os.getcwd())

try:
    from analysis.deep_analysis import analyze_top10_views, analyze_top100_coins
    print("✓ 导入成功")
    
    # 测试top10分析
    result = analyze_top10_views()
    print(f"✓ Top10分析成功, 获取{len(result['顶级视频列表'])}个视频")
    
    # 测试top100分析
    result2 = analyze_top100_coins()
    print(f"✓ Top100分析成功")
    
except Exception as e:
    print(f"✗ 错误: {e}")
    import traceback
    traceback.print_exc()
