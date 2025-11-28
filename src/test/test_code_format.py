import akshare as ak
import pandas as pd

def test_code_format():
    """测试不同格式的股票代码"""
    print('测试不同格式的股票代码：')
    
    # 测试不同格式的代码
    code_formats = ['sh600519', '600519', '600519.sh', '600519.sz']
    
    for code in code_formats:
        print(f'\n测试代码格式：{code}')
        try:
            # 使用较短的时间范围，减少请求时间
            df = ak.stock_zh_a_hist(
                symbol=code, 
                period='daily', 
                start_date='20241001', 
                end_date='20241005', 
                adjust='qfq'
            )
            
            if not df.empty:
                print(f'✓ 成功获取数据，返回 {len(df)} 条记录')
                print(df.head(1))
            else:
                print(f'✗ 获取到空数据')
                
        except Exception as e:
            print(f'✗ 失败：{e}')

if __name__ == '__main__':
    test_code_format()