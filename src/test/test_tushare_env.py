#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试环境变量TUSHARE_TOKEN的读取情况
"""

import os
import tushare as ts

def test_env_var():
    """测试环境变量是否能被正确读取"""
    print("=== 测试环境变量读取 ===")
    print(f"当前工作目录: {os.getcwd()}")
    
    # 直接打印环境变量
    token = os.environ.get('TUSHARE_TOKEN')
    print(f"os.environ.get('TUSHARE_TOKEN'): {token}")
    print(f"TUSHARE_TOKEN是否存在: {'是' if token else '否'}")
    print(f"TUSHARE_TOKEN长度: {len(token) if token else 0}")
    
    # 遍历所有环境变量，查找TUSHARE相关的
    print("\n=== 所有环境变量（TUSHARE相关） ===")
    for key, value in os.environ.items():
        if 'TUSHARE' in key.upper():
            print(f"{key}: {value}")
    
    # 测试tushare初始化
    print("\n=== 测试Tushare初始化 ===")
    if token:
        try:
            pro = ts.pro_api(token)
            print("✓ 成功初始化Tushare Pro")
            
            # 测试获取股票列表
            try:
                stock_basic = pro.stock_basic(exchange='', list_status='L', fields='ts_code,symbol,name,area,industry,list_date')
                print(f"✓ 成功获取股票列表，共 {len(stock_basic)} 条")
                print(f"   前3条数据:")
                print(stock_basic.head(3))
            except Exception as e:
                print(f"✗ 获取股票列表失败: {e}")
                import traceback
                traceback.print_exc()
                
        except Exception as e:
            print(f"✗ 初始化Tushare Pro失败: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("⚠ 未设置TUSHARE_TOKEN，跳过Tushare初始化测试")

if __name__ == "__main__":
    test_env_var()