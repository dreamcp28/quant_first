import akshare as ak
import pandas as pd

print("测试akshare是否能正常获取股票数据...")

try:
    # 测试获取贵州茅台的日线数据
    code = '600519'
    print(f"\n测试获取 {code} 的日线数据...")
    df = ak.stock_zh_a_hist(symbol=code, period="daily", start_date="20241201", end_date="20241206", adjust="qfq")
    print(f"日线数据获取成功，返回 {len(df)} 条记录")
    print("数据结构：")
    print(df.columns.tolist())
    print("\n最近5条数据：")
    print(df.tail())
    
    # 测试获取分钟数据
    print(f"\n测试获取 {code} 的分钟数据...")
    df_minute = ak.stock_zh_a_minute(symbol=code, period='1', adjust="qfq")
    print(f"分钟数据获取成功，返回 {len(df_minute)} 条记录")
    print("数据结构：")
    print(df_minute.columns.tolist())
    print("\n最近5条数据：")
    print(df_minute.tail())
    
    # 测试获取市场数据
    print(f"\n测试获取市场数据...")
    market_df = ak.stock_zh_a_spot_em()
    print(f"市场数据获取成功，返回 {len(market_df)} 条记录")
    print("数据结构：")
    print(market_df.columns.tolist())
    print("\n前5条数据：")
    print(market_df.head())
    
except Exception as e:
    print(f"\n获取数据失败：{e}")
    import traceback
    traceback.print_exc()