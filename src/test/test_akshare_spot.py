# 测试stock_zh_a_spot返回的数据结构
import akshare as ak
import pandas as pd

print("测试stock_zh_a_spot返回的数据结构...")

try:
    spot_data = ak.stock_zh_a_spot()
    print(f"获取成功，数据形状: {spot_data.shape}")
    print(f"数据列名: {list(spot_data.columns)}")
    print(f"数据前5行:")
    print(spot_data.head())
    
    # 查看数据类型
    print(f"\n数据类型:")
    print(spot_data.dtypes)
    
    # 查找贵州茅台的数据
    print(f"\n贵州茅台(600519)的数据:")
    maotai_data = spot_data[spot_data['代码'] == '600519']
    print(maotai_data)
    
    # 查看数据格式
    print(f"\n日期格式:")
    print(f"是否包含日期列: {'日期' in spot_data.columns}")
    print(f"是否包含时间列: {'时间' in spot_data.columns}")
    
    # 测试stock_zh_a_hist的不同参数
    print("\n测试stock_zh_a_hist的不同参数...")
    try:
        # 尝试使用较短的日期范围
        short_data = ak.stock_zh_a_hist(
            symbol="600519", 
            period="daily", 
            start_date="20241001", 
            end_date="20241231",
            adjust="qfq"
        )
        print(f"短日期范围获取成功，数据形状: {short_data.shape}")
    except Exception as e:
        print(f"短日期范围获取失败: {e}")
        
    # 尝试使用最新的日期
    today = pd.Timestamp.today().strftime("%Y%m%d")
    try:
        latest_data = ak.stock_zh_a_hist(
            symbol="600519", 
            period="daily", 
            start_date="20241201", 
            end_date=today,
            adjust="qfq"
        )
        print(f"最新日期获取成功，数据形状: {latest_data.shape}")
    except Exception as e:
        print(f"最新日期获取失败: {e}")
        
except Exception as e:
    print(f"获取数据失败: {e}")
    import traceback
    traceback.print_exc()