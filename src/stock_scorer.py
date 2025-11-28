# src/stock_scorer.py
"""
超短线个股评分引擎
"""

class StockScorer:
    def __init__(self, strongest_sectors):
        self.strongest_sectors = set(strongest_sectors or [])

    def meets_restriction(self, stock_info, restriction):
        """判断个股是否满足当前交易限制条件"""
        sector_ok = stock_info.get('sector', '') in self.strongest_sectors
        float_mv = stock_info.get('float_mv', 0)
        change_pct = stock_info.get('change_pct', 0)
        is_limit_down = stock_info.get('is_limit_down', False)
        regulatory_risk = stock_info.get('regulatory_risk', True)

        if restriction == "forbidden":
            return False
        elif restriction == "low_absorb_only":
            return (sector_ok and 
                    -8.0 <= change_pct < -3.0 and
                    not is_limit_down and
                    50 <= float_mv <= 300 and
                    not regulatory_risk)
        elif restriction == "top_leader_only":
            is_limit_up = stock_info.get('is_limit_up', False)
            seal_ratio = stock_info.get('seal_ratio', 0)
            return is_limit_up and sector_ok and seal_ratio > 0.3
        else:  # "none"
            return stock_info.get('is_limit_up', False) and sector_ok

    def score_stock(self, stock_info):
        """对个股进行综合评分（0-100）"""
        score = 0.0

        # 板块强度（30%）
        if stock_info.get('sector', '') in self.strongest_sectors:
            score += 30.0

        # 涨停质量（25%）
        if stock_info.get('is_limit_up', False):
            seal_ratio = stock_info.get('seal_ratio', 0)
            score += min(25.0, 10.0 + 15.0 * min(1.0, seal_ratio))

        # 筹码结构（20%）
        float_mv = stock_info.get('float_mv', 0)
        avg_turnover_rate = stock_info.get('avg_turnover_rate', 0)
        if 50 <= float_mv <= 300:
            score += 10.0
        if avg_turnover_rate > 3.0:
            score += 10.0

        # 资金认可（15%）
        if stock_info.get('has_institution', False):
            score += 15.0

        # 风险排除（10%）
        if not stock_info.get('regulatory_risk', True):
            score += 5.0
        if stock_info.get('consecutive_zt', 0) <= 2:
            score += 5.0

        return min(100.0, max(0.0, score))
