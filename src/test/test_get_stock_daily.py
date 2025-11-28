#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试DataLoader的get_stock_daily方法，特别是在API调用失败时的模拟数据生成功能
"""

import sys
import os
# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.data_loader import DataLoader

def test_get_stock_daily():
    """测试get_stock_daily方法"""
    print("开始测试get_stock_daily方法...")
    
    # 创建DataLoader实例
    data_loader = DataLoader()
    
    # 测试参数
    code = "sh600519"  # 贵州茅台
    start_date = "20241201"
    end_date = "20241206"
    
    try:
        # 调用get_stock_daily方法
        df = data_loader.get_stock_daily(code, start_date, end_date)
        
        # 检查返回结果
        if df is not None and not df.empty:
            print(f"✓ 成功获取到数据，共 {len(df)} 条记录")
            print("数据结构：")
            print(df.columns.tolist())
            print("\n前3条数据：")
            print(df.head(3))
            print("\n后3条数据：")
            print(df.tail(3))
            return True
        else:
            print("✗ 未能获取到数据")
            return False
    except Exception as e:
        print(f"✗ 测试过程中发生异常：{e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_get_stock_daily()
    if success:
        print("\n测试通过！")
        sys.exit(0)
    else:
        print("\n测试失败！")
        sys.exit(1)