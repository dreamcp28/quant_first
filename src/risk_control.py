# 风险控制模块

from .config import RISK_RULES

class RiskController:
    def __init__(self):
        self.risk_rules = RISK_RULES
    
    def judge_market_status(self, market_data):
        """判断当前市场状态"""
        # 提取市场数据
        market_up_ratio = market_data.get('market_up_ratio', 0.5)
        limit_down_stocks = market_data.get('limit_down_stocks', 0)
        shanghai_change = market_data.get('shanghai_change', 0)
        
        # 检查暂停条件
        if self._check_pause_conditions(market_data):
            return 'pause'
        
        # 检查谨慎条件
        if self._check_cautious_conditions(market_data):
            return 'cautious'
        
        # 检查安全条件
        if self._check_safe_conditions(market_data):
            return 'safe'
        
        # 默认状态
        return 'cautious'
    
    def _check_safe_conditions(self, market_data):
        """检查安全市场条件"""
        rules = self.risk_rules['safe']
        return (market_data.get('market_up_ratio', 0) > rules['up_ratio_threshold'] and
                market_data.get('limit_down_stocks', 0) < rules['limit_down_threshold'])
    
    def _check_cautious_conditions(self, market_data):
        """检查谨慎市场条件"""
        rules = self.risk_rules['cautious']
        return (market_data.get('shanghai_change', 0) < -rules['shanghai_drop_threshold'] or
                market_data.get('limit_down_stocks', 0) >= rules['limit_down_threshold'])
    
    def _check_pause_conditions(self, market_data):
        """检查暂停操作条件"""
        # 简单实现：如果上证指数跌幅超过3%或跌停家数超过50家
        return (market_data.get('shanghai_change', 0) < -3 or
                market_data.get('limit_down_stocks', 0) > 50)
    
    def get_recommendation_threshold(self, market_status):
        """根据市场状态获取推荐阈值"""
        return self.risk_rules[market_status]['recommend_threshold']
    
    def is_high_risk_stock(self, stock_features, market_status):
        """判断是否为高风险股票"""
        # 在谨慎市场状态下，排除高位股（BIAS20 > 8%）
        if market_status == 'cautious':
            bias20 = stock_features.get('bias20', 0)
            return bias20 > self.risk_rules['cautious']['bias20_threshold']
        return False
    
    def calculate_stop_loss(self, current_price, stock_features):
        """计算止损位"""
        # 简单实现：基于当前价格减去一定比例
        # 可以根据股票波动性调整，这里使用固定比例
        stop_loss_ratio = 2.0  # 2%止损
        return current_price * (1 - stop_loss_ratio / 100)
    
    def calculate_buy_range(self, current_price, stock_features):
        """计算买入区间"""
        # 简单实现：当前价格上下0.5%
        buy_interval = 0.5  # 0.5%区间
        return {
            'lower': current_price * (1 - buy_interval / 100),
            'upper': current_price * (1 + buy_interval / 100)
        }
    
    def generate_trade_suggestion(self, stock_features, current_price, probability, market_status):
        """生成交易建议"""
        # 检查是否高风险股票
        if self.is_high_risk_stock(stock_features, market_status):
            return {
                'suggestion': '不推荐',
                'reason': '当前市场谨慎，该股票处于高位',
                'buy_range': None,
                'stop_loss': None
            }
        
        # 获取推荐阈值
        threshold = self.get_recommendation_threshold(market_status)
        
        if probability >= threshold:
            # 生成买入区间和止损位
            buy_range = self.calculate_buy_range(current_price, stock_features)
            stop_loss = self.calculate_stop_loss(current_price, stock_features)
            
            return {
                'suggestion': '推荐',
                'reason': f'预测概率 {probability:.2%} 高于阈值 {threshold:.2%}',
                'buy_range': buy_range,
                'stop_loss': stop_loss
            }
        else:
            return {
                'suggestion': '不推荐',
                'reason': f'预测概率 {probability:.2%} 低于阈值 {threshold:.2%}',
                'buy_range': None,
                'stop_loss': None
            }