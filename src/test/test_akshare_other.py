import akshare as ak
import pandas as pd

print("测试akshare的其他股票数据接口...")

try:
    # 尝试使用不同的接口获取股票数据
    code = '600519'
    
    # 1. 尝试使用stock_zh_a_daily接口
    print(f"\n1. 测试使用stock_zh_a_daily接口获取 {code} 的日线数据...")
    df1 = ak.stock_zh_a_daily(symbol=code, start_date="20241201", end_date="20241206", adjust="qfq")
    print(f"stock_zh_a_daily获取成功，返回 {len(df1)} 条记录")
    print(df1.tail())
    
    # 2. 尝试使用stock_zh_a_hist_min_em接口
    print(f"\n2. 测试使用stock_zh_a_hist_min_em接口获取 {code} 的分钟数据...")
    df2 = ak.stock_zh_a_hist_min_em(symbol=code, start_date="20241206", end_date="20241206", period="1")
    print(f"stock_zh_a_hist_min_em获取成功，返回 {len(df2)} 条记录")
    print(df2.tail())
    
    # 3. 尝试获取股票基本信息
    print(f"\n3. 测试获取股票基本信息...")
    df3 = ak.stock_info_ah_name()
    print(f"股票基本信息获取成功，返回 {len(df3)} 条记录")
    print(df3.head())
    
except Exception as e:
    print(f"\n获取数据失败：{e}")
    import traceback
    traceback.print_exc()

print("\n测试完成，检查akshare版本：")
print(ak.__version__)