# 特征工程模块

import pandas as pd
import numpy as np
from ta.momentum import RSIIndicator
from ta.trend import SMAIndicator
from sklearn.linear_model import LinearRegression
from .config import TRADE_TIME, POSITIVE_KEYWORDS

class FeatureEngineer:
    def __init__(self):
        pass
    
    def calculate_volume_features(self, minute_data, daily_volume):
        """计算尾盘动能特征"""
        features = {}
        
        # 确保有数据
        if minute_data is None or minute_data.empty:
            features['last_30min_volume_ratio'] = 0
            features['last_15min_slope'] = 0
            return features
        
        # 转换时间格式
        minute_data['time_str'] = minute_data['time'].apply(lambda x: x.strftime('%H:%M'))
        
        # 计算最后30分钟成交量占比
        last_30min_start = TRADE_TIME['last_30min_start']
        last_30min_data = minute_data[minute_data['time_str'] >= last_30min_start]
        last_30min_volume = last_30min_data['volume'].sum() if not last_30min_data.empty else 0
        last_30min_volume_ratio = last_30min_volume / daily_volume if daily_volume > 0 else 0
        features['last_30min_volume_ratio'] = last_30min_volume_ratio
        
        # 计算最后15分钟价格线性回归斜率
        last_15min_start = TRADE_TIME['last_15min_start']
        last_15min_data = minute_data[minute_data['time_str'] >= last_15min_start]
        
        if len(last_15min_data) >= 3:  # 需要至少3个点来计算斜率
            # 准备时间序列（分钟数）
            time_points = np.array([i for i in range(len(last_15min_data))]).reshape(-1, 1)
            # 准备价格序列（收盘价，归一化到起始价格）
            prices = last_15min_data['close'].values
            base_price = prices[0]
            price_returns = (prices - base_price) / base_price * 100  # 转为百分比
            
            # 线性回归
            reg = LinearRegression()
            reg.fit(time_points, price_returns)
            slope = reg.coef_[0]  # %/分钟
            features['last_15min_slope'] = slope
        else:
            features['last_15min_slope'] = 0
        
        return features
    
    def calculate_tech_features(self, daily_data):
        """计算技术状态特征"""
        features = {}
        
        if daily_data is None or len(daily_data) < 20:
            features['rsi6'] = 50
            features['above_ma5'] = 0
            features['bias20'] = 0
            return features
        
        # 获取最新的收盘价
        latest_close = daily_data.iloc[-1]['close']
        
        # 计算RSI(6)
        rsi_indicator = RSIIndicator(close=daily_data['close'], window=6)
        rsi6 = rsi_indicator.rsi()
        features['rsi6'] = rsi6.iloc[-1] if len(rsi6) > 0 else 50
        
        # 计算是否站上5日均线
        ma5_indicator = SMAIndicator(close=daily_data['close'], window=5)
        ma5 = ma5_indicator.sma_indicator()
        features['above_ma5'] = 1 if latest_close > ma5.iloc[-1] else 0
        
        # 计算20日乖离率（BIAS）
        ma20_indicator = SMAIndicator(close=daily_data['close'], window=20)
        ma20 = ma20_indicator.sma_indicator()
        bias20 = (latest_close - ma20.iloc[-1]) / ma20.iloc[-1] * 100 if ma20.iloc[-1] > 0 else 0
        features['bias20'] = bias20
        
        return features
    
    def calculate_fund_features(self, fund_flow_data, daily_data):
        """计算资金信号特征"""
        features = {}
        
        # 主力净流入占比
        if fund_flow_data is not None and '主力净流入-净额' in fund_flow_data:
            main_net_flow = fund_flow_data['主力净流入-净额']
            total_volume = fund_flow_data.get('总成交金额', 1)  # 防止除以0
            main_net_flow_ratio = main_net_flow / total_volume * 100 if total_volume > 0 else 0
        else:
            main_net_flow_ratio = 0
        features['main_net_flow_ratio'] = main_net_flow_ratio
        
        # 量比（当日量 / 5日均量）
        if daily_data is not None and len(daily_data) >= 5:
            current_volume = daily_data.iloc[-1]['volume']
            # 计算前5日平均成交量（不包括今日）
            ma5_volume = daily_data['volume'].iloc[-6:-1].mean() if len(daily_data) > 5 else current_volume
            volume_ratio = current_volume / ma5_volume if ma5_volume > 0 else 1
        else:
            volume_ratio = 1
        features['volume_ratio'] = volume_ratio
        
        return features
    
    def calculate_sentiment_score(self, news_data):
        """计算舆情得分"""
        if news_data is None or news_data.empty:
            return 0
        
        # 检查是否包含正面关键词
        has_positive = False
        for _, row in news_data.iterrows():
            # 检查标题或内容是否包含正面关键词
            content = f"{row.get('标题', '')} {row.get('内容', '')}"
            if any(keyword in content for keyword in POSITIVE_KEYWORDS):
                has_positive = True
                break
        
        # 根据是否有正面新闻给出得分
        if has_positive:
            return np.random.uniform(0.3, 0.6)  # 随机生成0.3-0.6之间的得分
        else:
            return 0
    
    def calculate_market_features(self, market_data, zt_continue_return):
        """计算市场环境特征"""
        features = {
            'market_up_ratio': market_data.get('market_up_ratio', 0.5),
            'zt_continue_return': zt_continue_return
        }
        return features
    
    def calculate_all_features(self, code, date, stock_data, minute_data, fund_flow_data, news_data, market_data, zt_continue_return):
        """计算所有特征"""
        # 检查stock_data是否为空
        if stock_data is None or stock_data.empty:
            return None
        
        # 获取最新数据（对于未来日期，使用最后一条可用数据）
        latest_data = stock_data.iloc[-1]
        daily_volume = latest_data['volume']
        
        # 计算各项特征
        volume_features = self.calculate_volume_features(minute_data, daily_volume)
        tech_features = self.calculate_tech_features(stock_data)
        fund_features = self.calculate_fund_features(fund_flow_data, stock_data)
        sentiment_score = self.calculate_sentiment_score(news_data)
        market_features = self.calculate_market_features(market_data, zt_continue_return)
        
        # 整合所有特征
        all_features = {
            'code': code,
            'date': date,
            **volume_features,
            **tech_features,
            'news_score': sentiment_score,
            **market_features
        }
        
        return all_features
    
    def generate_labels(self, historical_data):
        """生成训练标签：y=1 if T+1 return ≥1%"""
        # 计算每日收益率
        historical_data['return'] = historical_data['close'].pct_change() * 100
        
        # 生成T+1日收益率
        historical_data['next_day_return'] = historical_data['return'].shift(-1)
        
        # 生成标签：1表示次日涨幅≥1%，0表示其他情况
        historical_data['label'] = historical_data['next_day_return'].apply(lambda x: 1 if x >= 1.0 else 0)
        
        # 过滤掉无效数据
        labeled_data = historical_data.dropna(subset=['label', 'next_day_return'])
        
        return labeled_data