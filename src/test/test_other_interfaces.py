import akshare as ak
import pandas as pd

def test_other_interfaces():
    """测试AKShare的其他历史数据接口"""
    print('测试AKShare的其他历史数据接口：')
    
    # 测试不同的历史数据接口
    interfaces = [
        ('stock_zh_a_hist', lambda: ak.stock_zh_a_hist(symbol='600519', period='daily', start_date='20241001', end_date='20241005', adjust='qfq')),
        ('stock_zh_a_daily', lambda: ak.stock_zh_a_daily(symbol='600519', start_date='20241001', end_date='20241005')),
        ('stock_zh_a_hist_min_em', lambda: ak.stock_zh_a_hist_min_em(symbol='sh600519', period='1', adjust='qfq')),
    ]
    
    for name, func in interfaces:
        print(f'\n测试接口：{name}')
        try:
            df = func()
            if not df.empty:
                print(f'✓ 成功获取数据，返回 {len(df)} 条记录')
                print(df.head(1))
            else:
                print(f'✗ 获取到空数据')
        except Exception as e:
            print(f'✗ 失败：{e}')

if __name__ == '__main__':
    test_other_interfaces()