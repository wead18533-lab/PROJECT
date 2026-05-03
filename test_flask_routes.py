#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试Flask应用的路由"""
import sys
import os
os.chdir('analysis_project')
sys.path.insert(0, os.getcwd())

from main import app

# 列出所有路由
print("Flask应用中注册的所有路由:")
for rule in sorted(app.url_map.iter_rules(), key=lambda r: str(r.rule)):
    if 'deep' in str(rule.rule):
        print(f"  ✓ {rule.rule} -> {rule.endpoint}")

print("\n测试路由...")

# 测试/deep-analysis路由
with app.test_client() as client:
    response = client.get('/deep-analysis')
    print(f"GET /deep-analysis -> {response.status_code}")
    if response.status_code != 200:
        print(f"  Response: {response.data[:200]}")
    
    # 测试API端点
    response = client.get('/analysis/deep/top10-views')
    print(f"GET /analysis/deep/top10-views -> {response.status_code}")
    if response.status_code == 200:
        data = response.get_json()
        print(f"  返回数据包含: {list(data.keys())}")
