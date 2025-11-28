#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试akshare获取sz000858(五粮液)日线数据的功能
包括正常情况和连接错误情况下的处理逻辑
"""

import sys
import os
import time
# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.data_loader import DataLoader

def test_get_sz000858_daily():
    """测试获取sz000858日线数据"""
    print("开始测试sz000858(五粮液)日线数据获取...")
    
    # 创建DataLoader实例
    data_loader = DataLoader()
    
    # 测试场景1：最近一周的数据
    print("\n=== 测试场景1：最近一周的数据 ===")
    test_scene("sz000858", "20251020", "20251120", data_loader)
    
    # 测试场景2：特定日期范围（用户报告的问题日期）
    print("\n=== 测试场景2：特定日期范围(20251027-20251126) ===")
    test_scene("sz000858", "20251027", "20251126", data_loader)
    
    # 测试场景3：单个日期
    print("\n=== 测试场景3：单个日期 ===")
    test_scene("sz000858", "20251126", "20251126", data_loader)
    
    # 测试场景4：对比不同股票代码格式
    print("\n=== 测试场景4：对比不同股票代码格式 ===")
    test_scene("000858", "20251120", "20251126", data_loader)
    
    # 测试场景5：测试数据完整性
    print("\n=== 测试场景5：测试数据完整性 ===")
    test_data_integrity("sz000858", "20251027", "20251126", data_loader)

def test_scene(code, start_date, end_date, data_loader):
    """测试单个场景"""
    try:
        # 记录开始时间
        start_time = time.time()
        
        # 调用get_stock_daily方法
        df = data_loader.get_stock_daily(code, start_date, end_date)
        
        # 计算耗时
        elapsed_time = time.time() - start_time
        
        # 检查返回结果
        if df is not None and not df.empty:
            print(f"✓ 成功获取{code}日线数据，时间范围：{start_date}至{end_date}")
            print(f"   耗时：{elapsed_time:.2f}秒")
            print(f"   数据条数：{len(df)}")
            print(f"   数据列名：{df.columns.tolist()}")
            print(f"   数据示例：")
            
            # 检查是否有date列
            if 'date' in df.columns:
                try:
                    # 转换为日期类型以便比较
                    import pandas as pd
                    df['date'] = pd.to_datetime(df['date'])
                    print(f"     最早日期：{df['date'].min().strftime('%Y-%m-%d')}")
                    print(f"     最晚日期：{df['date'].max().strftime('%Y-%m-%d')}")
                except Exception as e:
                    print(f"     日期转换失败：{e}")
                    print(f"     原始日期示例：{df['date'].head(1).values[0]}")
            else:
                print(f"     数据没有date列")
                
            # 检查必要列是否存在
            required_columns = ['open', 'close', 'high', 'low', 'volume']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"     缺少必要列：{missing_columns}")
            else:
                try:
                    print(f"     最新收盘价：{df['close'].iloc[-1]:.2f}")
                    print(f"     最新成交量：{df['volume'].iloc[-1]:,.0f}")
                except Exception as e:
                    print(f"     数据访问失败：{e}")
            
            # 打印前2条和后2条数据
            print(f"   前2条数据：")
            print(df.head(2))
            print(f"   后2条数据：")
            print(df.tail(2))
            
            return True
        else:
            print(f"✗ 未能获取{code}日线数据，时间范围：{start_date}至{end_date}")
            return False
    except Exception as e:
        print(f"✗ 测试{code}数据获取时发生异常，时间范围：{start_date}至{end_date}")
        print(f"   异常类型：{type(e).__name__}")
        print(f"   异常信息：{e}")
        import traceback
        traceback.print_exc()
        return False

def test_data_integrity(code, start_date, end_date, data_loader):
    """测试数据完整性"""
    try:
        # 调用get_stock_daily方法
        df = data_loader.get_stock_daily(code, start_date, end_date, verbose=False)
        
        if df is not None and not df.empty:
            print(f"✓ 成功获取{code}数据，开始完整性检查...")
            
            # 检查必要列是否存在
            required_columns = ['date', 'open', 'close', 'high', 'low', 'volume']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"   ✗ 缺少必要列：{missing_columns}")
            else:
                print(f"   ✓ 所有必要列都存在")
            
            # 检查数据类型
            print(f"   数据类型：")
            for col in df.columns:
                print(f"     {col}: {df[col].dtype}")
            
            # 检查是否有缺失值
            import pandas as pd
            missing_values = df.isnull().sum()
            if missing_values.sum() > 0:
                print(f"   ✗ 存在缺失值：")
                for col, count in missing_values.items():
                    if count > 0:
                        print(f"     {col}: {count}个缺失值")
            else:
                print(f"   ✓ 没有缺失值")
            
            # 检查成交量是否合理
            if 'volume' in df.columns:
                avg_volume = df['volume'].mean()
                max_volume = df['volume'].max()
                min_volume = df['volume'].min()
                print(f"   成交量统计：")
                print(f"     平均值：{avg_volume:,.0f}")
                print(f"     最大值：{max_volume:,.0f}")
                print(f"     最小值：{min_volume:,.0f}")
            
            return True
        else:
            print(f"✗ 未能获取{code}数据进行完整性检查")
            return False
    except Exception as e:
        print(f"✗ 测试{code}数据完整性时发生异常")
        print(f"   异常类型：{type(e).__name__}")
        print(f"   异常信息：{e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_get_sz000858_daily()
    print("\n测试完成！")
    sys.exit(0)