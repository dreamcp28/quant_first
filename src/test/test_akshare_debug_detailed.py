import akshare as ak
import requests
import json
import time

print("=== AkShare 详细调试脚本 ===")
print(f"AkShare 版本: {ak.__version__}")
print(f"Requests 版本: {requests.__version__}")
print("=" * 50)

# 1. 检查网络连接
def test_network():
    print("\n1. 检查网络连接:")
    try:
        response = requests.get("https://www.baidu.com", timeout=5)
        print(f"   百度连接成功，状态码: {response.status_code}")
    except Exception as e:
        print(f"   百度连接失败: {e}")
    
    try:
        response = requests.get("https://push2his.eastmoney.com", timeout=5)
        print(f"   东方财富连接成功，状态码: {response.status_code}")
    except Exception as e:
        print(f"   东方财富连接失败: {e}")

# 2. 检查akshare接口信息
def test_akshare_info():
    print("\n2. 检查AkShare接口信息:")
    # 打印所有包含"stock_zh"的接口
    stock_zh_apis = [api for api in dir(ak) if "stock_zh" in api]
    print(f"   包含'stock_zh'的接口数量: {len(stock_zh_apis)}")
    print("   前10个接口:", stock_zh_apis[:10])
    
    # 检查我们常用的接口
    test_apis = [
        "stock_zh_a_spot",
        "stock_zh_a_spot_em",
        "stock_zh_index_spot",
        "stock_zh_index_spot_em",
        "stock_zh_a_daily",
        "stock_zh_a_hist",
    ]
    
    for api in test_apis:
        if hasattr(ak, api):
            print(f"   ✓ {api} 接口存在")
        else:
            print(f"   ✗ {api} 接口不存在")

# 3. 详细测试单个接口，包括原始数据
def test_single_api(api_name, **kwargs):
    print(f"\n3. 测试接口 {api_name}:")
    print(f"   参数: {kwargs}")
    
    if not hasattr(ak, api_name):
        print(f"   ✗ 接口 {api_name} 不存在")
        return None
    
    api_func = getattr(ak, api_name)
    
    try:
        # 测试前先查看函数签名
        import inspect
        sig = inspect.signature(api_func)
        print(f"   函数签名: {sig}")
        
        # 执行API调用
        start_time = time.time()
        result = api_func(**kwargs)
        end_time = time.time()
        
        print(f"   ✓ 调用成功，耗时: {end_time - start_time:.2f}秒")
        
        # 打印结果类型和基本信息
        print(f"   结果类型: {type(result)}")
        if hasattr(result, "shape"):
            print(f"   数据形状: {result.shape}")
        if hasattr(result, "columns"):
            print(f"   列名: {list(result.columns)}")
        if hasattr(result, "head"):
            print(f"   前2行数据:\n{result.head(2)}")
        
        return result
    except Exception as e:
        print(f"   ✗ 调用失败: {type(e).__name__}: {e}")
        
        # 尝试获取更详细的错误信息
        import traceback
        traceback.print_exc()
        return None

# 4. 测试不同的市场数据接口
def test_market_data_apis():
    print("\n4. 测试不同的市场数据接口:")
    
    # 测试stock_zh_a_spot
    print("\n   4.1 测试 stock_zh_a_spot:")
    try:
        # 先尝试获取少量数据
        result = ak.stock_zh_a_spot()
        print(f"   ✓ 成功获取 {len(result)} 条数据")
        print(f"   列名: {list(result.columns)}")
        print(f"   前2行数据:\n{result.head(2)}")
    except Exception as e:
        print(f"   ✗ 失败: {type(e).__name__}: {e}")
    
    # 测试stock_zh_a_spot_em
    print("\n   4.2 测试 stock_zh_a_spot_em:")
    try:
        result = ak.stock_zh_a_spot_em()
        print(f"   ✓ 成功获取 {len(result)} 条数据")
        print(f"   列名: {list(result.columns)}")
        print(f"   前2行数据:\n{result.head(2)}")
    except Exception as e:
        print(f"   ✗ 失败: {type(e).__name__}: {e}")
    
    # 测试stock_zh_index_spot_em
    print("\n   4.3 测试 stock_zh_index_spot_em:")
    try:
        result = ak.stock_zh_index_spot_em()
        print(f"   ✓ 成功获取 {len(result)} 条数据")
        print(f"   列名: {list(result.columns)}")
        print(f"   前2行数据:\n{result.head(2)}")
    except Exception as e:
        print(f"   ✗ 失败: {type(e).__name__}: {e}")

# 5. 测试股票日线数据接口
def test_stock_daily_apis():
    print("\n5. 测试股票日线数据接口:")
    
    test_codes = ["600519", "000858"]  # 贵州茅台和五粮液
    
    for code in test_codes:
        print(f"\n   5.1 测试股票 {code} 的日线数据:")
        
        # 测试stock_zh_a_daily
        print(f"   5.1.1 测试 stock_zh_a_daily 接口:")
        try:
            result = ak.stock_zh_a_daily(symbol=code, start_date="20241101", end_date="20241130")
            print(f"   ✓ 成功获取 {len(result)} 条数据")
            print(f"   前2行数据:\n{result.head(2)}")
        except Exception as e:
            print(f"   ✗ 失败: {type(e).__name__}: {e}")
        
        # 测试stock_zh_a_hist
        print(f"   5.1.2 测试 stock_zh_a_hist 接口:")
        try:
            result = ak.stock_zh_a_hist(symbol=code, period="daily", start_date="20241101", end_date="20241130")
            print(f"   ✓ 成功获取 {len(result)} 条数据")
            print(f"   列名: {list(result.columns)}")
            print(f"   前2行数据:\n{result.head(2)}")
        except Exception as e:
            print(f"   ✗ 失败: {type(e).__name__}: {e}")

# 6. 检查AkShare的配置和环境
def test_akshare_config():
    print("\n6. 检查AkShare配置和环境:")
    
    # 检查akshare的缓存目录
    import os
    cache_dir = os.path.join(os.path.expanduser("~"), ".akshare")
    print(f"   AkShare缓存目录: {cache_dir}")
    if os.path.exists(cache_dir):
        print(f"   缓存目录存在，包含文件: {os.listdir(cache_dir)}")
    
    # 检查代理设置
    print(f"   Requests代理设置: {requests.utils.getproxies()}")
    print(f"   环境变量HTTP_PROXY: {os.environ.get('HTTP_PROXY', 'None')}")
    print(f"   环境变量HTTPS_PROXY: {os.environ.get('HTTPS_PROXY', 'None')}")

# 7. 测试tushare
print("\n7. 测试Tushare:")
try:
    import tushare as ts
    print(f"   Tushare版本: {ts.__version__}")
    
    # 检查tushare token
    import os
    token = os.environ.get('TUSHARE_TOKEN')
    print(f"   TUSHARE_TOKEN环境变量: {'已设置' if token else '未设置'}")
    
    if token:
        try:
            pro = ts.pro_api(token)
            print("   ✓ 成功初始化tushare pro")
            
            # 测试获取股票列表
            stock_basic = pro.stock_basic(exchange='', list_status='L', fields='ts_code,symbol,name,area,industry,list_date')
            print(f"   ✓ 成功获取股票列表，共 {len(stock_basic)} 条")
            print(f"   前2行数据:\n{stock_basic.head(2)}")
        except Exception as e:
            print(f"   ✗ 初始化tushare pro失败: {e}")
    else:
        print("   ⚠ 未设置TUSHARE_TOKEN，跳过tushare测试")
except Exception as e:
    print(f"   ✗ 导入tushare失败: {e}")

# 主函数
if __name__ == "__main__":
    test_network()
    test_akshare_info()
    test_single_api("stock_zh_a_spot_em")
    test_market_data_apis()
    test_stock_daily_apis()
    test_akshare_config()
    print("\n=== 调试结束 ===")