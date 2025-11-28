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
    
    # 计算市场数据
    print("\n计算市场数据...")
    
    # 计算上涨家数占比
    up_stocks = spot_data[spot_data['涨跌幅'] > 0].shape[0]
    total_stocks = spot_data.shape[0]
    market_up_ratio = up_stocks / total_stocks if total_stocks > 0 else 0
    print(f"上涨家数占比: {market_up_ratio:.2%}")
    
    # 获取涨跌停数据
    limit_down_stocks = spot_data[spot_data['涨跌幅'] <= -9.8].shape[0]
    limit_up_stocks = spot_data[spot_data['涨跌幅'] >= 9.8].shape[0]
    print(f"跌停家数: {limit_down_stocks}")
    print(f"涨停家数: {limit_up_stocks}")
    
    # 获取上证指数数据
    print(f"\n查找上证指数...")
    # 查看是否有上证指数相关数据
    index_data = spot_data[spot_data['代码'].str.contains('000001|sh000001')]
    print(f"找到的指数数据: {index_data}")
    
    # 尝试获取上证指数
    try:
        print("\n尝试获取上证指数日线数据...")
        sh_index = ak.stock_zh_index_daily(symbol="sh000001")
        print(f"获取成功，数据形状: {sh_index.shape}")
        print(f"数据列名: {list(sh_index.columns)}")
        print(f"最新数据:")
        print(sh_index.tail())
        
        # 计算上证指数涨跌幅
        if not sh_index.empty:
            sh_change = sh_index.iloc[-1]['涨跌幅']
            print(f"上证指数最新涨跌幅: {sh_change:.2f}%")
    except Exception as e:
        print(f"获取上证指数日线数据失败: {e}")
        
    # 测试获取单只股票的实时数据
    print(f"\n查找贵州茅台(600519)的实时数据...")
    maotai_data = spot_data[spot_data['代码'] == '600519']
    print(f"贵州茅台实时数据: {maotai_data}")
    
    # 查看spot_data中是否有日期或时间信息
    print(f"\n检查日期和时间信息...")
    print(f"是否包含日期列: {'日期' in spot_data.columns}")
    print(f"是否包含时间列: {'时间' in spot_data.columns}")
    print(f"是否包含trade_date列: {'trade_date' in spot_data.columns}")
    
    # 尝试获取其他指数
    print(f"\n测试获取其他指数...")
    index_apis = [
        "stock_zh_index_daily",
        "stock_zh_index_spot_em",
        "stock_sz_index_spot",
        "stock_sse_index_spot"
    ]
    
    for api_name in index_apis:
        try:
            print(f"   测试 {api_name}")
            api_func = getattr(ak, api_name)
            if api_name == "stock_zh_index_daily":
                data = api_func(symbol="sh000001")
            else:
                data = api_func()
            print(f"   获取成功，数据形状: {data.shape}")
            print(f"   数据列: {list(data.columns)}")
        except Exception as e:
            print(f"   失败: {e}")
    
    # 尝试获取实时数据的日期
    print(f"\n当前系统时间: {pd.Timestamp.now()}")
    print(f"当前日期字符串: {pd.Timestamp.now().strftime('%Y%m%d')}")
    
except Exception as e:
    print(f"获取数据失败: {e}")
    import traceback
    traceback.print_exc()