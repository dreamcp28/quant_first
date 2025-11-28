# 测试akshare的基本功能
import akshare as ak
import pandas as pd

print("测试akshare版本:")
print(f"akshare版本: {ak.__version__}")

# 测试获取上证指数日线数据
try:
    print("\n测试获取上证指数日线数据...")
    sh_index = ak.stock_zh_index_daily(symbol="sh000001")
    print(f"获取成功，数据形状: {sh_index.shape}")
    print(f"数据前5行: {sh_index.head()}")
except Exception as e:
    print(f"获取失败: {e}")
    import traceback
    traceback.print_exc()

# 测试获取单只股票的日线数据
try:
    print("\n测试获取贵州茅台(600519)日线数据...")
    stock_data = ak.stock_zh_a_hist(symbol="600519", period="daily", start_date="20240101", end_date="20241231")
    print(f"获取成功，数据形状: {stock_data.shape}")
    print(f"数据前5行: {stock_data.head()}")
except Exception as e:
    print(f"获取失败: {e}")
    import traceback
    traceback.print_exc()

# 测试获取市场实时数据
try:
    print("\n测试获取市场实时数据...")
    market_data = ak.stock_zh_a_spot_em()
    print(f"获取成功，数据形状: {market_data.shape}")
    print(f"数据前5行: {market_data.head()}")
except Exception as e:
    print(f"获取失败: {e}")
    import traceback
    traceback.print_exc()