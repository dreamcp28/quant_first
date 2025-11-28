#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试akshare连接错误的处理逻辑
特别是针对东方财富API连接错误的情况
"""

import sys
import os
import time
import requests
# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.data_loader import DataLoader

def test_akshare_connection_error():
    """测试akshare连接错误的处理逻辑"""
    print("开始测试akshare连接错误处理逻辑...")
    
    # 创建DataLoader实例
    data_loader = DataLoader()
    
    # 测试场景1：直接测试akshare的stock_zh_a_hist API
    print("\n=== 测试场景1：直接测试akshare API ===")
    test_akshare_direct_api()
    
    # 测试场景2：测试数据加载器的重试机制
    print("\n=== 测试场景2：测试数据加载器的重试机制 ===")
    test_retry_mechanism(data_loader)
    
    # 测试场景3：测试不同代码的连接情况
    print("\n=== 测试场景3：测试不同代码的连接情况 ===")
    test_different_codes(data_loader)
    
    # 测试场景4：测试连接超时设置
    print("\n=== 测试场景4：测试连接超时设置 ===")
    test_connection_timeout()

def test_akshare_direct_api():
    """直接测试akshare API"""
    try:
        import akshare as ak
        
        # 移除股票代码前缀，只保留纯数字代码
        pure_code = "000858"  # 五粮液
        start_date = "20251027"
        end_date = "20251126"
        
        print(f"直接调用ak.stock_zh_a_hist API获取{pure_code}数据...")
        start_time = time.time()
        
        # 设置请求超时
        requests.adapters.DEFAULT_RETRIES = 2
        requests.adapters.DEFAULT_TIMEOUT = 10  # 设置默认超时时间
        
        df = ak.stock_zh_a_hist(
            symbol=pure_code,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust="qfq"
        )
        
        elapsed_time = time.time() - start_time
        
        if df is not None and not df.empty:
            print(f"✓ 直接调用API成功，耗时：{elapsed_time:.2f}秒")
            print(f"   数据条数：{len(df)}")
            print(f"   数据列名：{df.columns.tolist()}")
        else:
            print(f"✗ 直接调用API返回空数据，耗时：{elapsed_time:.2f}秒")
            
    except Exception as e:
        print(f"✗ 直接调用API失败，异常类型：{type(e).__name__}")
        print(f"   异常信息：{e}")
        import traceback
        traceback.print_exc()

def test_retry_mechanism(data_loader):
    """测试数据加载器的重试机制"""
    try:
        code = "sz000858"
        start_date = "20251027"
        end_date = "20251126"
        
        print(f"测试{code}的重试机制...")
        start_time = time.time()
        
        df = data_loader.get_stock_daily(code, start_date, end_date)
        
        elapsed_time = time.time() - start_time
        
        if df is not None and not df.empty:
            print(f"✓ 重试机制成功，耗时：{elapsed_time:.2f}秒")
            print(f"   数据条数：{len(df)}")
        else:
            print(f"✗ 重试机制失败，耗时：{elapsed_time:.2f}秒")
            
    except Exception as e:
        print(f"✗ 测试重试机制时发生异常：{e}")
        import traceback
        traceback.print_exc()

def test_different_codes(data_loader):
    """测试不同股票代码的连接情况"""
    codes = ["sz000858", "sh600519", "sz000001", "sh600000"]
    start_date = "20251120"
    end_date = "20251126"
    
    for code in codes:
        print(f"\n测试{code}...")
        try:
            start_time = time.time()
            df = data_loader.get_stock_daily(code, start_date, end_date, verbose=False)
            elapsed_time = time.time() - start_time
            
            if df is not None and not df.empty:
                print(f"   ✓ 成功，耗时：{elapsed_time:.2f}秒")
            else:
                print(f"   ✗ 失败，耗时：{elapsed_time:.2f}秒")
        except Exception as e:
            print(f"   ✗ 异常：{type(e).__name__}")

def test_connection_timeout():
    """测试不同超时设置的效果"""
    try:
        import akshare as ak
        
        pure_code = "000858"
        start_date = "20251027"
        end_date = "20251126"
        
        timeout_settings = [5, 10, 15]
        
        for timeout in timeout_settings:
            print(f"\n测试超时设置：{timeout}秒")
            try:
                # 设置超时
                requests.adapters.DEFAULT_TIMEOUT = timeout
                
                start_time = time.time()
                df = ak.stock_zh_a_hist(
                    symbol=pure_code,
                    period="daily",
                    start_date=start_date,
                    end_date=end_date,
                    adjust="qfq"
                )
                elapsed_time = time.time() - start_time
                
                if df is not None and not df.empty:
                    print(f"   ✓ 成功，实际耗时：{elapsed_time:.2f}秒")
                else:
                    print(f"   ✗ 返回空数据，实际耗时：{elapsed_time:.2f}秒")
            except Exception as e:
                print(f"   ✗ 失败，异常：{type(e).__name__}")
    except Exception as e:
        print(f"测试超时设置时发生异常：{e}")
        import traceback
        traceback.print_exc()

def test_eastmoney_api():
    """测试东方财富API的直接连接"""
    print("\n=== 测试场景4：直接测试东方财富API ===")
    
    # 东方财富API的URL（从错误信息中提取）
    url = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
    params = {
        "fields1": "f1,f2,f3,f4,f5,f6",
        "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f116",
        "ut": "7eea3edcaed734bea9cbfc24409ed989",
        "klt": "101",
        "fqt": "1",
        "secid": "0.000858",
        "beg": "20251027",
        "end": "20251126"
    }
    
    try:
        print("直接请求东方财富API...")
        start_time = time.time()
        
        # 设置请求头，模拟浏览器请求
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        elapsed_time = time.time() - start_time
        
        if response.status_code == 200:
            print(f"✓ 东方财富API请求成功，耗时：{elapsed_time:.2f}秒")
            print(f"   响应状态码：{response.status_code}")
            print(f"   响应内容长度：{len(response.text)}字符")
            # 打印前100个字符
            print(f"   响应内容前100字符：{response.text[:100]}...")
        else:
            print(f"✗ 东方财富API请求失败，耗时：{elapsed_time:.2f}秒")
            print(f"   响应状态码：{response.status_code}")
    except Exception as e:
        print(f"✗ 东方财富API请求异常：{e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_akshare_connection_error()
    test_eastmoney_api()
    print("\n测试完成！")
    sys.exit(0)