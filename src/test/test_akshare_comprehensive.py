# 全面测试akshare的API和网络连接
import akshare as ak
import pandas as pd
import requests
import socket

print("全面测试akshare的API和网络连接...")

# 测试网络连接
def test_network():
    print("\n1. 测试网络连接...")
    try:
        # 测试DNS解析
        socket.gethostbyname("www.baidu.com")
        print("   DNS解析成功")
        
        # 测试HTTP请求
        response = requests.get("http://www.baidu.com", timeout=5)
        print(f"   HTTP请求成功，状态码: {response.status_code}")
        
        # 测试HTTPS请求
        response = requests.get("https://www.baidu.com", timeout=5)
        print(f"   HTTPS请求成功，状态码: {response.status_code}")
        
        return True
    except Exception as e:
        print(f"   网络连接测试失败: {e}")
        return False

# 测试akshare的API
def test_akshare_api():
    print("\n2. 测试akshare API...")
    
    # 测试获取股票列表
    try:
        print("   测试获取股票列表...")
        stock_list = ak.stock_zh_a_spot_em()
        print(f"   获取成功，股票数量: {len(stock_list)}")
        print(f"   前5只股票: {stock_list[['代码', '名称']].head().values.tolist()}")
        return True, stock_list
    except Exception as e:
        print(f"   获取股票列表失败: {e}")
        return False, None

# 测试获取历史数据
def test_historical_data(stock_code="600519"):
    print(f"\n3. 测试获取股票{stock_code}的历史数据...")
    
    # 尝试不同的API
    apis_to_test = [
        ("stock_zh_a_hist", {
            "symbol": stock_code, 
            "period": "daily", 
            "start_date": "20240101", 
            "end_date": "20240131",
            "adjust": "qfq"
        }),
        ("stock_zh_a_hist", {
            "symbol": stock_code, 
            "period": "weekly", 
            "start_date": "20240101", 
            "end_date": "20241231",
            "adjust": "qfq"
        }),
        ("stock_zh_a_hist", {
            "symbol": stock_code, 
            "period": "daily", 
            "start_date": "20230101", 
            "end_date": "20230131",
            "adjust": "qfq"
        }),
    ]
    
    for api_name, params in apis_to_test:
        try:
            print(f"   测试 {api_name} {params}")
            api_func = getattr(ak, api_name)
            data = api_func(**params)
            print(f"   获取成功，数据形状: {data.shape}")
            print(f"   数据列: {list(data.columns)}")
            return True, data
        except Exception as e:
            print(f"   失败: {e}")
    
    return False, None

# 测试获取实时数据
def test_real_time_data():
    print("\n4. 测试获取实时数据...")
    
    apis_to_test = [
        "stock_zh_a_spot_em",
        "stock_zh_a_spot",
        "stock_zh_index_spot",
    ]
    
    for api_name in apis_to_test:
        try:
            print(f"   测试 {api_name}")
            api_func = getattr(ak, api_name)
            data = api_func()
            print(f"   获取成功，数据形状: {data.shape}")
            return True, data
        except Exception as e:
            print(f"   失败: {e}")
    
    return False, None

# 测试其他数据
def test_other_data():
    print("\n5. 测试获取其他数据...")
    
    try:
        print("   测试获取指数列表...")
        index_list = ak.stock_zh_index_spot()
        print(f"   获取成功，指数数量: {len(index_list)}")
        print(f"   前5个指数: {index_list.head().values.tolist()}")
        return True, index_list
    except Exception as e:
        print(f"   获取指数列表失败: {e}")
        return False, None

# 执行测试
if __name__ == "__main__":
    print(f"akshare版本: {ak.__version__}")
    
    network_ok = test_network()
    if not network_ok:
        print("\n网络连接问题，无法继续测试")
        exit(1)
    
    api_ok, stock_list = test_akshare_api()
    if api_ok:
        # 如果获取到股票列表，使用第一个股票代码测试历史数据
        if stock_list is not None and not stock_list.empty:
            first_code = stock_list.iloc[0]['代码']
            test_historical_data(first_code)
    
    test_real_time_data()
    test_other_data()
    
    print("\n测试完成")