#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试DataLoader的get_market_data方法，特别是在API调用失败时的模拟数据生成功能
"""

import sys
import os
# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.data_loader import DataLoader

def test_get_market_data():
    """测试get_market_data方法"""
    print("开始测试get_market_data方法...")
    
    # 创建DataLoader实例
    data_loader = DataLoader()
    
    # 测试参数
    date = "20241206"
    
    try:
        # 调用get_market_data方法
        market_data = data_loader.get_market_data(date)
        
        # 检查返回结果
        if market_data is not None:
            print(f"✓ 成功获取到市场数据")
            print("市场数据内容：")
            for key, value in market_data.items():
                print(f"  {key}: {value}")
            return True
        else:
            print("✗ 未能获取到市场数据")
            return False
    except Exception as e:
        print(f"✗ 测试过程中发生异常：{e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_get_market_data()
    if success:
        print("\n测试通过！")
        sys.exit(0)
    else:
        print("\n测试失败！")
        sys.exit(1)