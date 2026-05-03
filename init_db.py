#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
数据库初始化和验证脚本
用来检查和创建缺失的作者字段
"""

import sys
import os

# 添加爬虫项目到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'crawler_project'))

from crawler_project.db import ensure_author_columns, get_conn

def verify_columns():
    """验证表结构"""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        
        print("\n📋 检查表结构...\n")
        
        cursor.execute("DESCRIBE bilibili视频数据")
        columns = cursor.fetchall()
        
        author_field_exists = False
        author_id_field_exists = False
        
        for col in columns:
            col_name = col[0]
            col_type = col[1]
            
            if col_name == '作者':
                author_field_exists = True
                print(f"✅ 作者字段: {col_type}")
            elif col_name == '作者ID':
                author_id_field_exists = True
                print(f"✅ 作者ID字段: {col_type}")
        
        if not author_field_exists:
            print("❌ 作者字段不存在")
        if not author_id_field_exists:
            print("❌ 作者ID字段不存在")
        
        cursor.close()
        conn.close()
        
        return author_field_exists and author_id_field_exists
        
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        return False

def main():
    print("=" * 50)
    print("🔧 Bilibili数据库初始化工具")
    print("=" * 50)
    
    # 创建字段
    print("\n1️⃣  创建缺失的字段...")
    ensure_author_columns()
    
    # 验证字段
    print("\n2️⃣  验证字段...")
    if verify_columns():
        print("\n✅ 数据库初始化成功！")
        print("\n现在可以运行爬虫:")
        print("  cd crawler_project && python app.py")
        print("\n或启动分析平台:")
        print("  cd analysis_project && python main.py")
    else:
        print("\n⚠️  数据库初始化可能有问题，请手动检查")

if __name__ == "__main__":
    main()
