# src/market_state.py
"""
V2.0 超短线市场状态判断模块
基于14:30盘中快照（用日终数据近似），输出交易限制类型
"""

class MarketStateJudge:
    def __init__(self):
        pass

    def calculate_sentiment_score(self, market_data):
        """计算市场情绪综合得分（0-100）"""
        score = 0.0
        
        # 1. 涨跌停强度比（0-20分）
        zt = market_data.get('limit_up_count', 0)
        dt = market_data.get('limit_down_count', 0)
        total = max(1, zt + dt)
        ratio = (zt - dt) / total
        score += (ratio + 1) * 10  # 映射到 [0, 20]

        # 2. 大盘趋势（0-20分）
        sh_chg = market_data.get('sh_change_1430', 0)
        score += min(20.0, max(0.0, 10.0 + sh_chg * 2))

        # 3. 成交量活跃度（0-20分）
        vol_ratio = market_data.get('volume_ratio_1430', 1.0)
        score += min(20.0, max(0.0, vol_ratio * 10))

        # 4. 北向资金态度（0-20分）
        north = market_data.get('north_flow_1430', 0)  # 单位：亿元
        score += min(20.0, max(0.0, 10.0 + north / 5))

        # 5. 连板赚钱效应（0-20分）
        cont_rate = market_data.get('continuous_zt_success_rate', 0.5)
        score += cont_rate * 20

        return min(100.0, max(0.0, score))

    def check_extreme_risk(self, market_data):
        """检查是否触发极端风险（强制禁止交易）"""
        # 规则1: 跌停异常且北向大幅流出
        if (market_data.get('limit_down_count', 0) > 15 and 
            market_data.get('north_flow_1430', 0) < -30):
            return True

        # 规则2: 亏钱效应扩散
        if market_data.get('avg_open_premium_yesterday', 0) < -2.0:
            return True

        # 规则3: 放量破位
        if (market_data.get('sh_change_1430', 0) < -1.5 and 
            market_data.get('volume_ratio_1430', 0) > 1.2):
            return True

        return False

    def judge(self, market_data):
        """
        判断市场状态
        返回: (trade_restriction, sentiment_score)
        trade_restriction: "forbidden", "low_absorb_only", "top_leader_only", "none"
        """
        if self.check_extreme_risk(market_data):
            return "forbidden", 0.0

        score = self.calculate_sentiment_score(market_data)

        if score < 20:
            return "low_absorb_only", score
        elif score <= 40 or score > 75:
            return "top_leader_only", score
        elif 40 < score <= 75:
            return "none", score
        else:
            return "forbidden", score
