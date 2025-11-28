# 测试akshare的替代API
import akshare as ak
import pandas as pd

print("测试akshare的替代API调用方式...")

# 尝试使用不同的参数获取股票数据
try:
    print("\n测试1: 使用stock_zh_a_hist - period='daily', adjust='qfq'...")
    stock_data = ak.stock_zh_a_hist(
        symbol="600519", 
        period="daily", 
        start_date="20240101", 
        end_date="20241231",
        adjust="qfq"
    )
    print(f"获取成功，数据形状: {stock_data.shape}")
    print(f"数据列: {list(stock_data.columns)}")
except Exception as e:
    print(f"获取失败: {e}")

# 尝试使用stock_zh_a_minute获取分钟数据
try:
    print("\n测试2: 使用stock_zh_a_minute获取1分钟数据...")
    minute_data = ak.stock_zh_a_minute(symbol="sh600519", period="1")
    print(f"获取成功，数据形状: {minute_data.shape}")
except Exception as e:
    print(f"获取失败: {e}")

# 尝试使用stock_zh_a_spot获取实时数据
try:
    print("\n测试3: 使用stock_zh_a_spot获取实时数据...")
    spot_data = ak.stock_zh_a_spot()
    print(f"获取成功，数据形状: {spot_data.shape}")
except Exception as e:
    print(f"获取失败: {e}")

# 尝试使用stock_sse_zh_a_spot获取上交所实时数据
try:
    print("\n测试4: 使用stock_sse_zh_a_spot获取上交所实时数据...")
    sse_data = ak.stock_sse_zh_a_spot()
    print(f"获取成功，数据形状: {sse_data.shape}")
except Exception as e:
    print(f"获取失败: {e}")

# 尝试使用stock_zh_a_latest获取最新行情
try:
    print("\n测试5: 使用stock_zh_a_latest获取最新行情...")
    latest_data = ak.stock_zh_a_latest()
    print(f"获取成功，数据形状: {latest_data.shape}")
except Exception as e:
    print(f"获取失败: {e}")