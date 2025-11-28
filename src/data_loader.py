# 数据加载模块

import akshare as ak
import tushare as ts
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import requests
from .config import WATCHLIST_PATH, FEEDBACK_PATH, TRADE_TIME

class DataLoader:
    def __init__(self):
        pass
    
    def read_watchlist(self):
        """读取用户自选股列表"""
        try:
            watchlist = pd.read_csv(WATCHLIST_PATH)
            # 确保代码格式正确，前补零至6位，添加市场前缀（深市：sz，沪市：sh）
            watchlist['code'] = watchlist['code'].astype(str).apply(lambda x: x.zfill(6))  # 补零至6位
            watchlist['code'] = watchlist['code'].apply(lambda x: f'sh{x}' if x.startswith('6') else f'sz{x}')
            return watchlist
        except FileNotFoundError:
            print(f"警告：未找到自选股文件 {WATCHLIST_PATH}，使用默认示例")
            return None
    
    def read_feedback(self):
        """读取用户反馈数据"""
        try:
            feedback = pd.read_csv(FEEDBACK_PATH)
            return feedback
        except FileNotFoundError:
            return None
    
    def get_stock_daily(self, code, start_date, end_date, verbose=True):
        """获取股票日线数据"""
        if verbose:
            print(f"正在获取 {code} 日线数据...")
        
        # 首先检查本地是否有缓存数据
        # 这里可以添加缓存逻辑，暂时跳过
        
        # 移除股票代码前缀，只保留纯数字代码
        pure_code = code.replace('sh', '').replace('sz', '')
        
        # 转换日期格式，确保是YYYYMMDD格式
        start_dt = datetime.strptime(start_date, '%Y%m%d')
        end_dt = datetime.strptime(end_date, '%Y%m%d')
        current_dt = datetime.now()
        
        # 检查是否请求未来日期数据
        if end_dt > current_dt:
            if verbose:
                print(f"警告：请求包含未来日期数据 ({end_date})，可能导致API失败")
            # 调整结束日期为当前日期
            end_dt = current_dt
            end_date = end_dt.strftime('%Y%m%d')
        
        # 尝试使用akshare获取数据
        max_retries = 2  # 减少重试次数，避免过多请求
        for retry in range(max_retries):
            try:
                # 设置请求超时
                import requests
                session = requests.Session()
                session.mount('http://', requests.adapters.HTTPAdapter(max_retries=3))
                session.mount('https://', requests.adapters.HTTPAdapter(max_retries=3))
                session.timeout = 15  # 设置会话超时时间
                
                # 使用 akshare 获取股票日线数据
                df = ak.stock_zh_a_hist(
                    symbol=pure_code,
                    period="daily",
                    start_date=start_date,
                    end_date=end_date,
                    adjust="qfq"
                )
                
                if df is not None and not df.empty:
                    if verbose:
                        print(f"成功获取 {code} 日线数据，共 {len(df)} 条记录")
                    
                    # 处理不同接口返回的不同列名
                    column_mapping = {
                        '日期': 'date',
                        '开盘': 'open',
                        'open': 'open',
                        '开盘价': 'open',
                        '收盘': 'close',
                        'close': 'close',
                        '收盘价': 'close',
                        '最高': 'high',
                        'high': 'high',
                        '最高价': 'high',
                        '最低': 'low',
                        'low': 'low',
                        '最低价': 'low',
                        '成交量': 'volume',
                        'volume': 'volume',
                        '成交额': 'amount',
                        'amount': 'amount',
                        '换手率': 'turnover',
                        'turnover': 'turnover',
                        '涨跌幅': 'change_pct'
                    }
                    
                    # 重命名列
                    df = df.rename(columns=column_mapping)
                    
                    # 确保必要的列存在
                    required_columns = ['date', 'open', 'close', 'high', 'low', 'volume']
                    missing_columns = [col for col in required_columns if col not in df.columns]
                    if missing_columns:
                        if verbose:
                            print(f"获取的 {code} 日线数据缺少必要列 {missing_columns}")
                        # 尝试使用默认值填充
                        for col in missing_columns:
                            df[col] = 0
                    
                    # 转换日期格式
                    df['date'] = pd.to_datetime(df['date'])
                    
                    # 只保留需要的列
                    df = df[required_columns + ['amount', 'turnover']].fillna(0)
                    return df
            except requests.exceptions.Timeout as e:
                if verbose:
                    print(f"akshare获取 {code} 日线数据超时，第 {retry+1} 次重试：{e}")
                time.sleep(3)  # 超时情况下等待3秒后重试
            except requests.exceptions.ConnectionError as e:
                if verbose:
                    print(f"akshare获取 {code} 日线数据连接错误，第 {retry+1} 次重试：{e}")
                time.sleep(3)  # 连接错误情况下等待3秒后重试
            except Exception as e:
                if verbose:
                    print(f"akshare获取 {code} 日线数据失败，第 {retry+1} 次重试：{e}")
                time.sleep(3)  # 其他错误情况下等待3秒后重试
        
        # akshare失败，尝试使用tushare
        try:
            if verbose:
                print(f"尝试使用tushare获取 {code} 日线数据...")
            # 转换代码格式，tushare 使用的是带市场后缀的格式
            ts_code = f"{code.replace('sh', '').replace('sz', '')}.SH" if code.startswith('sh') else f"{code.replace('sh', '').replace('sz', '')}.SZ"
            
            # 初始化tushare
            if not hasattr(self, 'ts_pro') or self.ts_pro is None:
                # 尝试使用环境变量中的TUSHARE_TOKEN，如果没有则跳过
                import os
                tushare_token = os.environ.get('TUSHARE_TOKEN', '')
                if tushare_token:
                    self.ts_pro = ts.pro_api(tushare_token)
                else:
                    if verbose:
                        print("未设置TUSHARE_TOKEN环境变量，跳过tushare")
                    # 不返回，让程序自然继续执行后续代码
                    self.ts_pro = None
            
            # 只有当self.ts_pro不为None时，才使用tushare获取数据
            if self.ts_pro is not None:
                # 使用tushare获取日线数据
                df = self.ts_pro.daily(ts_code=ts_code, start_date=start_date, end_date=end_date)
                
                if df is not None and not df.empty:
                    if verbose:
                        print(f"成功获取 {code} 日线数据，共 {len(df)} 条记录")
                    # 处理tushare返回的数据格式
                    df['date'] = pd.to_datetime(df['trade_date'])
                    
                    # 重命名列
                    df = df.rename(columns={
                        'open': 'open',
                        'close': 'close',
                        'high': 'high',
                        'low': 'low',
                        'vol': 'volume',
                        'amount': 'amount'
                    })
                    
                    # 只保留需要的列
                    df = df[['date', 'open', 'close', 'high', 'low', 'volume', 'amount']].fillna(0)
                    return df
        except Exception as e:
            if verbose:
                print(f"使用 tushare 获取 {code} 日线数据失败: {e}")
        
        # 尝试使用其他akshare API获取数据
        try:
            if verbose:
                print(f"尝试使用其他akshare API获取 {code} 数据...")
            
            # 尝试使用不同的API
            api_list = [
                ('stock_zh_a_daily', {'symbol': code, 'start_date': start_date, 'end_date': end_date}),
                ('stock_zh_a_hist_em', {'symbol': pure_code, 'start_date': start_date, 'end_date': end_date, 'adjust': 'qfq'})
            ]
            
            for api_name, kwargs in api_list:
                try:
                    if hasattr(ak, api_name):
                        df = getattr(ak, api_name)(**kwargs)
                        if df is not None and not df.empty:
                            if verbose:
                                print(f"成功获取 {code} 日线数据，共 {len(df)} 条记录")
                            
                            # 处理不同接口返回的不同列名
                            column_mapping = {
                                '日期': 'date',
                                '开盘': 'open',
                                'open': 'open',
                                '开盘价': 'open',
                                '收盘': 'close',
                                'close': 'close',
                                '收盘价': 'close',
                                '最高': 'high',
                                'high': 'high',
                                '最高价': 'high',
                                '最低': 'low',
                                'low': 'low',
                                '最低价': 'low',
                                '成交量': 'volume',
                                'volume': 'volume',
                                '成交额': 'amount',
                                'amount': 'amount',
                                '换手率': 'turnover',
                                'turnover': 'turnover',
                                '涨跌幅': 'change_pct',
                                '成交': 'volume',  # 某些API使用"成交"作为成交量列名
                                '交易日期': 'date',
                                '股票代码': 'code'
                            }
                            
                            # 重命名列
                            df = df.rename(columns=column_mapping)
                            
                            # 确保必要的列存在
                            required_columns = ['date', 'open', 'close', 'high', 'low', 'volume']
                            missing_columns = [col for col in required_columns if col not in df.columns]
                            if missing_columns:
                                if verbose:
                                    print(f"获取的 {code} 日线数据缺少必要列 {missing_columns}")
                                # 尝试使用默认值填充
                                for col in missing_columns:
                                    df[col] = 0
                            
                            # 转换日期格式
                            df['date'] = pd.to_datetime(df['date'])
                            
                            # 只保留需要的列
                            df = df[required_columns + ['amount', 'turnover']].fillna(0)
                            return df
                except Exception as e:
                    if verbose:
                        print(f"使用 {api_name} API获取 {code} 数据失败: {e}")
                    continue
        except Exception as e:
            if verbose:
                print(f"使用其他akshare API获取 {code} 数据失败: {e}")
        
        # 如果所有尝试都失败，返回None，而不是模拟数据
        if verbose:
            print(f"无法获取 {code} 的日线数据，所有尝试都失败")
        return None

    
    def get_stock_minute(self, code, date, freq='1'):
        """获取股票分钟级数据"""
        try:
            # 使用 akshare 获取分钟数据
            df = ak.stock_zh_a_minute(symbol=code, period=freq, adjust="qfq")
            
            # 修复datetime列问题
            if 'datetime' not in df.columns:
                # 检查是否有其他时间相关列
                if '时间' in df.columns:
                    df['datetime'] = pd.to_datetime(df['时间'])
                elif 'date' in df.columns and 'time' in df.columns:
                    df['datetime'] = pd.to_datetime(df['date'] + ' ' + df['time'])
                else:
                    print(f"获取 {code} {date} 分钟数据失败：没有时间列")
                    return None
            else:
                df['datetime'] = pd.to_datetime(df['datetime'])
            
            df['date'] = df['datetime'].dt.date
            df['time'] = df['datetime'].dt.time
            # 筛选指定日期的数据
            df = df[df['date'] == pd.to_datetime(date).date()]
            
            # 确保所有必需列都存在
            required_columns = ['open', 'close', 'volume']
            for col in required_columns:
                if col not in df.columns:
                    # 检查是否有其他名称的相同含义列
                    if col == 'volume' and '成交量' in df.columns:
                        df['volume'] = df['成交量']
                    elif col in ['open', 'close']:
                        # 检查中文列名
                        cn_col = '开盘' if col == 'open' else '收盘'
                        if cn_col in df.columns:
                            df[col] = df[cn_col]
            
            # 筛选出需要的列
            available_columns = [col for col in ['datetime', 'date', 'time', 'open', 'close', 'volume'] if col in df.columns]
            return df[available_columns]
        except Exception as e:
            print(f"获取 {code} {date} 分钟数据失败：{e}")
            return None
    
    def get_stock_fund_flow(self, code):
        """获取个股资金流向数据"""
        try:
            # 移除股票代码前缀，只保留纯数字代码
            pure_code = code.replace('sh', '').replace('sz', '')
            
            # 尝试使用正确的参数名
            try:
                # 检查akshare是否有该函数
                if hasattr(ak, 'stock_individual_fund_flow'):
                    # 尝试不同参数名
                    try:
                        df = ak.stock_individual_fund_flow(stock=pure_code)
                    except TypeError:
                        try:
                            df = ak.stock_individual_fund_flow(stock_code=pure_code)
                        except TypeError:
                            df = ak.stock_individual_fund_flow(code=pure_code)
                    
                    if not df.empty:
                        return df.iloc[0].to_dict()
            except Exception as e:
                print(f"获取 {code} 资金流向数据失败：{e}")
                return None
        except Exception as e:
            print(f"获取 {code} 资金流向数据失败：{e}")
            return None
    
    def get_market_data(self, date):
        """获取市场行情数据"""
        print(f"\n开始获取市场数据，日期：{date}")
        
        # 初始化默认值
        market_up_ratio = 0.5
        limit_down_stocks = 100
        limit_up_stocks = 50
        sh_change = 0
        
        # 1. 尝试使用tushare获取数据（如果配置了token）
        try:
            import os
            token = os.environ.get('TUSHARE_TOKEN')
            if token:
                print("尝试使用tushare获取市场数据...")
                pro = ts.pro_api(token)
                
                # 获取当前日期或指定日期的市场数据
                trade_date = date.replace('-', '')
                
                # 获取全市场行情数据
                daily_data = pro.daily(trade_date=trade_date)
                if not daily_data.empty:
                    # 计算上涨家数占比
                    up_stocks = daily_data[daily_data['pct_chg'] > 0].shape[0]
                    total_stocks = daily_data.shape[0]
                    market_up_ratio = up_stocks / total_stocks if total_stocks > 0 else 0.5
                    
                    # 计算涨停和跌停家数
                    limit_up_stocks = daily_data[daily_data['pct_chg'] >= 9.8].shape[0]
                    limit_down_stocks = daily_data[daily_data['pct_chg'] <= -9.8].shape[0]
                    
                    print(f"✓ 使用tushare成功获取市场数据：上涨家数占比 {market_up_ratio:.2f}，涨停 {limit_up_stocks} 家，跌停 {limit_down_stocks} 家")
            
            # 获取上证指数数据
            index_data = pro.index_daily(ts_code='000001.SH', trade_date=trade_date)
            if not index_data.empty:
                sh_change = index_data['pct_chg'].iloc[0] if 'pct_chg' in index_data.columns else 0
                print(f"✓ 使用tushare成功获取上证指数涨跌幅：{sh_change}%")
        except Exception as e:
            print(f"✗ 使用tushare获取市场数据失败：{e}")
        
        # 2. 如果tushare失败，尝试使用akshare获取数据
        if market_up_ratio == 0.5:  # 只有在tushare没有成功获取数据时才尝试akshare
            try:
                # 尝试使用akshare获取市场数据，增加多种备选API和错误处理
                print("尝试使用akshare获取市场数据...")
                
                df = None
                # 尝试多种akshare API获取全市场行情
                api_list = [
                    ('stock_zh_a_spot', {}),
                    ('stock_zh_a_spot_em', {})
                ]
                
                for api_name, kwargs in api_list:
                    try:
                        if hasattr(ak, api_name):
                            print(f"尝试使用 {api_name} API...")
                            df = getattr(ak, api_name)(**kwargs)
                            
                            # 检查返回数据是否为有效的DataFrame且非空
                            if isinstance(df, pd.DataFrame) and not df.empty:
                                # 检查是否为HTML错误页面（通过检查关键列是否存在）
                                if any(col in df.columns for col in ['涨跌幅', 'pct_chg', '代码', '名称']):
                                    print(f"✓ 使用 {api_name} 成功获取市场数据，共 {len(df)} 条记录")
                                    break
                                else:
                                    print(f"✗ {api_name} 返回的数据格式异常，跳过")
                    except Exception as e:
                        print(f"✗ API {api_name} 调用失败：{e}")
                        continue
                
                if df is not None and not df.empty:
                    # 确定涨跌幅列名
                    if '涨跌幅' in df.columns:
                        pct_col = '涨跌幅'
                    elif 'pct_chg' in df.columns:
                        pct_col = 'pct_chg'
                    else:
                        print("✗ 未找到涨跌幅相关列，使用默认值")
                        pct_col = None
                    
                    if pct_col is not None:
                        # 计算上涨家数占比
                        up_stocks = df[df[pct_col] > 0].shape[0]
                        total_stocks = df.shape[0]
                        market_up_ratio = up_stocks / total_stocks if total_stocks > 0 else 0.5
                        
                        # 获取涨跌停数据
                        limit_down_stocks = df[df[pct_col] <= -9.8].shape[0]
                        limit_up_stocks = df[df[pct_col] >= 9.8].shape[0]
                        
                        print(f"✓ 成功计算市场数据：上涨家数占比 {market_up_ratio:.2f}，涨停 {limit_up_stocks} 家，跌停 {limit_down_stocks} 家")
                else:
                    print("✗ 无法获取市场行情数据，所有akshare API都失败")
            except Exception as e:
                print(f"✗ 使用akshare获取市场数据时发生未知错误：{e}")
        
        # 3. 尝试获取上证指数数据（如果之前没有成功获取）
        if sh_change == 0:
            try:
                print("尝试获取上证指数数据...")
                # 尝试多种API获取上证指数
                sh_index = None
                sh_api_list = [
                    ('stock_zh_index_daily', {'symbol': 'sh000001'}),
                    ('stock_zh_index_hist', {'symbol': 'sh000001', 'period': 'daily', 'start_date': date.replace('-', ''), 'end_date': date.replace('-', '')}),
                    ('stock_zh_index_spot_em', {}),
                    ('stock_zh_index_spot', {})
                ]
                
                for api_name, kwargs in sh_api_list:
                    try:
                        if hasattr(ak, api_name):
                            print(f"尝试使用 {api_name} 获取上证指数...")
                            sh_index = getattr(ak, api_name)(**kwargs)
                            if isinstance(sh_index, pd.DataFrame) and not sh_index.empty:
                                print(f"✓ {api_name} 返回有效数据")
                                break
                    except Exception as e:
                        print(f"✗ 上证指数API {api_name} 调用失败：{e}")
                        continue
                
                if sh_index is not None and not sh_index.empty:
                    # 处理不同API返回的不同列名
                    if '日期' in sh_index.columns:
                        sh_index['date'] = pd.to_datetime(sh_index['日期'])
                    elif 'trade_date' in sh_index.columns:
                        sh_index['date'] = pd.to_datetime(sh_index['trade_date'])
                    elif 'date' in sh_index.columns:
                        sh_index['date'] = pd.to_datetime(sh_index['date'])
                    else:
                        # 如果没有日期列，假设最后一行是最新数据
                        sh_index['date'] = pd.to_datetime(date)
                    
                    sh_index = sh_index.sort_values('date')
                    
                    # 确定涨跌幅列名
                    if '涨跌幅' in sh_index.columns:
                        sh_pct_col = '涨跌幅'
                    elif 'pct_chg' in sh_index.columns:
                        sh_pct_col = 'pct_chg'
                    else:
                        # 如果没有涨跌幅列，计算涨跌幅
                        if {'open', 'close'}.issubset(sh_index.columns):
                            sh_index['涨跌幅'] = (sh_index['close'] - sh_index['open']) / sh_index['open'] * 100
                            sh_pct_col = '涨跌幅'
                        else:
                            print("✗ 未找到上证指数的涨跌幅相关列，无法计算涨跌幅")
                            sh_pct_col = None
                    
                    if sh_pct_col:
                        sh_change = sh_index.iloc[-1][sh_pct_col] if not sh_index.empty else 0
                        print(f"✓ 成功获取上证指数涨跌幅：{sh_change}%")
            except Exception as e:
                print(f"✗ 获取上证指数失败，使用默认值：{e}")
        
        # 4. 如果所有尝试都失败，确保返回合理的默认值
        print(f"\n最终市场数据：")
        print(f"  - 上涨家数占比：{market_up_ratio:.2f}")
        print(f"  - 涨停家数：{limit_up_stocks}")
        print(f"  - 跌停家数：{limit_down_stocks}")
        print(f"  - 上证指数涨跌幅：{sh_change}%")
        
        return {
            'market_up_ratio': market_up_ratio,
            'limit_down_stocks': limit_down_stocks,
            'limit_up_stocks': limit_up_stocks,
            'shanghai_change': sh_change
        }
    
    def get_zt_stocks_continue_return(self, date):
        """获取昨日涨停股今日平均收益"""
        try:
            print("正在获取昨日涨停股今日平均收益...")
            # 获取昨日日期
            yesterday = (pd.to_datetime(date) - timedelta(days=1)).strftime('%Y%m%d')
            
            # 获取昨日涨停股
            zt_stocks = ak.stock_zt_pool_em(date=yesterday)
            if zt_stocks.empty:
                print("昨日没有涨停股")
                return 0
            
            # 获取这些股票今日的涨跌幅
            today = pd.to_datetime(date).strftime('%Y%m%d')
            total_return = 0
            valid_count = 0
            
            print(f"正在分析 {len(zt_stocks)} 只昨日涨停股...")
            for code in zt_stocks['代码']:
                try:
                    # 转换为 akshare 格式
                    ak_code = f'sh{code}' if code.startswith('6') else f'sz{code}'
                    stock_data = self.get_stock_daily(ak_code, today, today, verbose=False)
                    if not stock_data.empty:
                        # 计算今日涨跌幅
                        change = (stock_data.iloc[0]['close'] - stock_data.iloc[0]['open']) / stock_data.iloc[0]['open'] * 100
                        total_return += change
                        valid_count += 1
                except Exception as e:
                    continue
            
            avg_return = total_return / valid_count if valid_count > 0 else 0
            print(f"昨日涨停股今日平均收益：{avg_return:.2f}%")
            return avg_return
        except Exception as e:
            print(f"获取昨日涨停股收益失败：{e}")
            return 0
    
    def get_news_data(self, code, date):
        """获取股票相关新闻"""
        all_news = []
        stock_code = code.split('.')[0].replace('sh', '').replace('sz', '')
        
        try:
            # 简化新闻数据获取，只使用可靠的新闻接口
            print(f"获取 {code} 相关新闻...")
            
            # 1. 获取上市公司公告（更可靠的数据源）
            try:
                if hasattr(ak, 'stock_announcement'):
                    announcement_df = ak.stock_announcement(symbol=stock_code)
                    if not announcement_df.empty:
                        # 过滤当天公告
                        announcement_df['ann_date'] = pd.to_datetime(announcement_df['ann_date'])
                        announcement_df['发布日期'] = announcement_df['ann_date'].dt.strftime('%Y%m%d')
                        announcement_df = announcement_df[announcement_df['发布日期'] == date]
                        if not announcement_df.empty:
                            announcement_df['source'] = 'announcement'
                            announcement_df['content_type'] = '公司公告'
                            announcement_df = announcement_df.rename(columns={
                                'title': '标题',
                                'ann_date': '发布时间',
                                'content': '内容'
                            })
                            if set(['标题', '发布时间', '内容']).issubset(announcement_df.columns):
                                all_news.append(announcement_df[['标题', '发布时间', '内容', 'source', 'content_type']])
            except Exception as e:
                print(f"获取上市公司公告失败：{e}")
            
            # 2. 新浪财经新闻接口已不存在，不再尝试
            # 3. 可以添加其他可靠的新闻接口
            
            # 合并所有新闻
            if all_news:
                combined_news = pd.concat(all_news, ignore_index=True)
                # 按发布时间排序
                combined_news = combined_news.sort_values('发布时间', ascending=False)
                return combined_news
            else:
                print(f"未获取到 {code} 的相关新闻")
                return None
        except Exception as e:
            print(f"获取 {code} 新闻数据失败：{e}")
            return None
    
    def get_historical_data_for_training(self, start_date, end_date):
        """获取全市场历史数据用于训练"""
        try:
            # 使用 akshare 获取股票列表
            stock_list = ak.stock_zh_a_spot_em()
            # 只选择部分股票以提高效率
            sample_stocks = stock_list.sample(min(100, len(stock_list)))
            
            all_data = []
            failed_count = 0
            
            for _, row in sample_stocks.iterrows():
                code = row['代码']
                ak_code = f'sh{code}' if code.startswith('6') else f'sz{code}'
                stock_data = self.get_stock_daily(ak_code, start_date, end_date)
                
                if stock_data is not None and len(stock_data) > 30:
                    # 添加股票代码列
                    stock_data['code'] = code
                    all_data.append(stock_data)
                else:
                    failed_count += 1
                    print(f"获取 {ak_code} 训练数据失败")
                    
                # 如果失败次数超过总尝试次数的一半，终止程序
                if failed_count > len(sample_stocks) / 2:
                    print(f"获取训练数据失败次数过多（{failed_count}/{len(sample_stocks)}），终止程序")
                    return None
            
            if all_data:
                return pd.concat(all_data, ignore_index=True)
            else:
                print("无法获取足够的训练数据")
                return None
        except Exception as e:
            print(f"获取训练数据失败：{e}")
            return None
def get_limit_up_down_count(self, date_str):
    """获取非ST涨停/跌停家数（截至当日收盘，用于近似14:30）"""
    try:
        df = ak.stock_zt_pool_em(date=date_str.replace('-', ''))
        if df.empty:
            return 0, 0
        
        # 过滤ST
        df = df[~df['名称'].str.contains('ST')]
        zt = len(df[df['涨跌幅'] > 9.8])
        dt = len(df[df['涨跌幅'] < -9.8])
        return zt, dt
    except Exception as e:
        print(f"获取涨跌停数据失败: {e}")
        return 0, 0

def get_stock_limit_info(self, symbol, date_str):
    """获取个股涨停信息（封单、时间等）"""
    try:
        df = ak.stock_zt_pool_dtgc_em(date=date_str.replace('-', ''))
        if df.empty:
            return None
        
        pure_code = symbol.replace('sh', '').replace('sz', '')
        row = df[df['代码'] == pure_code]
        if row.empty:
            return None
        
        row = row.iloc[0]
        return {
            'is_limit_up': row['涨跌幅'] > 9.8,
            'first_limit_time': row.get('首次封板时间', ''),
            'last_limit_time': row.get('最后封板时间', ''),
            'seal_amount': float(row.get('封单额', 0)),      # 万元
            'turnover': float(row.get('成交额', 0)) / 10000, # 转为亿元
            'consecutive_days': int(row.get('连板数', 0))
        }
    except Exception as e:
        print(f"获取 {symbol} 涨停详情失败: {e}")
        return None

def get_strongest_sectors(self, date_str, top_k=3, min_amount=50):
    """获取最强板块（涨幅前3且成交额>50亿）"""
    try:
        df = ak.stock_board_industry_summary(symbol="沪深京")
        if df.empty:
            return []
        
        # 转换成交额为亿元
        df['成交额'] = pd.to_numeric(df['成交额'].str.replace('亿', ''), errors='coerce')
        df['涨跌幅'] = pd.to_numeric(df['涨跌幅'].str.replace('%', ''), errors='coerce')
        
        # 筛选
        filtered = df[
            (df['成交额'] >= min_amount) &
            (df['涨跌幅'].notna())
        ].sort_values('涨跌幅', ascending=False)
        
        return filtered.head(top_k)['板块名称'].tolist()
    except Exception as e:
        print(f"获取板块数据失败: {e}")
        return []
