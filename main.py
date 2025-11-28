# 主入口文件
import os
import sys
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.config import *
from src.data_loader import DataLoader
from src.feature_engineering import FeatureEngineer
from src.model import StockPredictionModel
from src.risk_control import RiskController
from src.report_generator import ReportGenerator


class StockAnalysisSystem:
    def __init__(self):
        self.data_loader = DataLoader()
        self.feature_engineer = FeatureEngineer()
        self.model = StockPredictionModel()
        self.risk_controller = RiskController()
        self.report_generator = ReportGenerator()
        
        # 确保目录存在
        ensure_dir(DATA_DIR)
        ensure_dir(OUTPUT_DIR)
    
    def run_daily_analysis(self, date=None, short_term=False):
        """执行每日分析"""
        if short_term:
            return self._run_short_term_analysis(date)
        
        # 使用当前日期或指定日期
        if date is None:
            date = get_current_date()
        elif len(date) == 10:  # 如果是 YYYY-MM-DD 格式，转换为 YYYYMMDD
            date = date.replace('-', '')
        
        # 验证日期有效性（允许未来日期进行测试）
        if not is_valid_date(date, allow_future=True):
            print(f"错误：{date} 不是有效的日期格式")
            return
        
        formatted_date = f"{date[:4]}-{date[4:6]}-{date[6:]}"
        print(f"开始执行 {formatted_date} 每日分析...")
        
        # 读取自选股
        watchlist = self.data_loader.read_watchlist()
        if watchlist.empty:
            print("未找到自选股，无法执行分析")
            return
        
        print(f"自选股列表：")
        for _, row in watchlist.iterrows():
            print(f"  {row['code']} {row['name']}")
        
        # 加载模型
        if not self.model.load_model():
            print("模型未找到，跳过模型训练")
            # 直接使用默认模型参数进行预测
        
        # 获取市场数据
        print("获取市场数据...")
        market_data = self.data_loader.get_market_data(date)
        if market_data is None:
            print("错误：无法获取市场数据，终止分析")
            return
            
        # 获取昨日涨停股今日平均收益（作为市场情绪指标）
        print("获取市场情绪指标（昨日涨停股今日平均收益）...")
        zt_continue_return = self.data_loader.get_zt_stocks_continue_return(date)
        
        # 判断市场状态
        market_status = self.risk_controller.judge_market_status(market_data)
        print(f"当前市场状态：{market_status}")
        
        # 开始分析用户自选股
        print("\n=== 开始分析用户自选股 ===")
        stock_results = []
        
        for _, row in watchlist.iterrows():
            code = row['code']
            name = row['name']
            print(f"\n正在分析：{code} {name}...")
            
            try:
                # 获取股票数据
                start_date = (pd.to_datetime(date) - timedelta(days=30)).strftime('%Y%m%d')
                stock_data = self.data_loader.get_stock_daily(code, start_date, date)
                if stock_data is None or stock_data.empty:
                    print(f"{code} 没有获取到日线数据，跳过")
                    continue
                
                # 获取今日分钟数据
                minute_data = self.data_loader.get_stock_minute(code, date)
                
                # 获取资金流向数据
                fund_flow_data = self.data_loader.get_stock_fund_flow(code)
                
                # 获取新闻数据
                news_data = self.data_loader.get_news_data(code, date)
                
                # 计算所有特征
                features = self.feature_engineer.calculate_all_features(
                    code, date, stock_data, minute_data, fund_flow_data, news_data, market_data, zt_continue_return
                )
                
                if features:
                    # 转换特征为DataFrame
                    feature_df = pd.DataFrame([features])
                    # 移除非特征列
                    feature_cols = [col for col in feature_df.columns if col not in ['code', 'date']]
                    feature_df = feature_df[feature_cols]
                    
                    # 预测概率
                    probability = self.model.predict(feature_df)
                    
                    # 计算预期收益
                    expected_return = self.model.calculate_expected_return(probability, feature_df)
                    
                    # 获取SHAP解释
                    driving_factors = self.model.explain_predictions(feature_df)
                    
                    # 生成交易建议
                    current_price = stock_data.iloc[-1]['close'] if not stock_data.empty else 0
                    trade_suggestion = self.risk_controller.generate_trade_suggestion(
                        features, current_price, probability, market_status
                    )
                    
                    # 生成操作建议文本
                    if trade_suggestion['suggestion'] == '推荐':
                        stop_loss = trade_suggestion['stop_loss']
                        operation_suggestion = f"14:50–14:55 买入，止损位 {stop_loss:.2f} 元"
                    else:
                        operation_suggestion = trade_suggestion['reason']
                    
                    # 保存结果
                    stock_result = {
                        'code': code,
                        'name': name,
                        'probability': probability,
                        'expected_return': expected_return,
                        'driving_factors': driving_factors,
                        'suggestion': trade_suggestion['suggestion'],
                        'operation_suggestion': operation_suggestion
                    }
                    stock_results.append(stock_result)
                    
            except Exception as e:
                print(f"分析 {code} {name} 时出错：{e}")
                continue
        
        # 生成报告
        if stock_results:
            report_path = self.report_generator.generate_daily_report(formatted_date, market_status, stock_results)
            print(f"报告已生成：{report_path}")
        
        print("每日分析执行完毕！")

    def _run_short_term_analysis(self, date=None):
        """超短线专用分析流程"""
        from src.market_state import MarketStateJudge
        from src.stock_scorer import StockScorer
        
        today = date or datetime.now().strftime("%Y-%m-%d")
        formatted_date = today.replace("-", "")
        
        print(f"\n【超短线模式】分析日期: {today}")
        
        # 1. 加载基础市场数据（复用原有逻辑）
        market_data_old = self.data_loader.get_market_data(formatted_date)
        if market_data_old is None:
            print("❌ 无法获取基础市场数据，终止超短分析")
            return
        
        # 2. 获取超短专用数据
        zt_count, dt_count = self.data_loader.get_limit_up_down_count(today)
        strongest_sectors = self.data_loader.get_strongest_sectors(today)
        
        market_data = {
            'limit_up_count': zt_count,
            'limit_down_count': dt_count,
            'sh_change_1430': market_data_old.get('shanghai_change', 0),
            'volume_ratio_1430': market_data_old.get('volume', 1) / max(1, market_data_old.get('avg_volume_20d', 1)),
            'north_flow_1430': market_data_old.get('north_money_flow', 0) / 1e8,  # 转亿元
            'continuous_zt_success_rate': 0.5,  # 可后续增强
            'avg_open_premium_yesterday': market_data_old.get('zt_continue_return', 0)
        }
        
        # 3. 判断市场状态
        judge = MarketStateJudge()
        trade_restriction, sentiment_score = judge.judge(market_data)
        can_trade = trade_restriction != "forbidden"
        
        print(f"市场情绪得分: {sentiment_score:.1f}, 交易限制: {trade_restriction}")
        
        if not can_trade:
            print("❌ 市场状态禁止交易")
            return
        
        # 4. 加载自选股
        watchlist = self.data_loader.read_watchlist()
        if watchlist.empty:
            print("⚠️ 自选股为空")
            return
        
        scored_stocks = []
        
        for _, row in watchlist.iterrows():
            code = row['code']
            name = row['name']
            
            # 获取涨停信息
            limit_info = self.data_loader.get_stock_limit_info(code, today)
            if not limit_info:
                continue
            
            # 构建 stock_info（简化版，实际需补全行业、流通市值等）
            stock_info = {
                'sector': '通用板块',  # TODO: 从行业映射表获取
                'is_limit_up': limit_info['is_limit_up'],
                'is_limit_down': limit_info['is_limit_down'],
                'change_pct': 10.0 if limit_info['is_limit_up'] else -5.0,
                'float_mv': 100.0,  # TODO: 从基本面获取
                'seal_ratio': limit_info['seal_amount'] / (limit_info['turnover'] * 10000) if limit_info['turnover'] > 0 else 0,
                'consecutive_zt': limit_info['consecutive_days'],
                'regulatory_risk': False,
                'has_institution': False,
                'avg_turnover_rate': 5.0
            }
            
            scorer = StockScorer(strongest_sectors)
            if scorer.meets_restriction(stock_info, trade_restriction):
                score = scorer.score_stock(stock_info)
                scored_stocks.append((code, name, score, stock_info))
        
        # 5. 输出推荐
        if scored_stocks:
            best = max(scored_stocks, key=lambda x: x[2])
            code, name, score, info = best
            print(f"\n✅ 【超短推荐】{code} {name} (得分: {score:.1f})")
            print(f"   所属板块: {info['sector']}, 涨停时间: {limit_info.get('first_limit_time', 'N/A')}")
            print(f"   操作建议: 14:50–14:55 买入，次日10:00前卖出，止损位 -3%")
        else:
            print("⚠️ 无符合条件的标的")

    def train_initial_model(self, end_date=None):
        """训练初始模型"""
        print("开始训练初始模型...")
        
        # 使用当前日期或指定日期
        if end_date is None:
            end_date = get_current_date()
        
        # 计算开始日期（180天前）
        start_date = (pd.to_datetime(end_date) - timedelta(days=TRAIN_DAYS)).strftime('%Y%m%d')
        
        # 获取历史数据（这里使用全市场数据的简化版本）
        historical_data = self.data_loader.get_historical_data_for_training(start_date, end_date)
        
        # 创建训练数据
        X, y = self.model.create_train_data(historical_data, self.feature_engineer)
        
        # 训练模型
        if X is not None and y is not None:
            success = self.model.train_initial_model(X, y)
            if success:
                print("初始模型训练成功！")
            else:
                print("初始模型训练失败！")
        else:
            print("无法创建训练数据，初始模型训练失败！")
    
    def run_incremental_training(self):
        """执行增量训练"""
        print("开始执行增量训练...")
        
        # 读取反馈数据
        feedback = self.data_loader.read_feedback()
        if feedback is None or feedback.empty:
            print("未找到反馈数据，无法执行增量训练")
            return
        
        # 获取最近的反馈数据
        latest_feedback = feedback.sort_values('date').tail(100)  # 使用最近100条反馈
        
        # 这里简化处理，实际应该使用反馈数据重新训练模型
        # 我们使用反馈数据对应的股票历史数据进行增量训练
        
        # 获取最近的日期
        latest_date = latest_feedback['date'].max()
        start_date = (pd.to_datetime(latest_date) - timedelta(days=30)).strftime('%Y%m%d')
        
        # 获取所有涉及的股票代码
        stock_codes = latest_feedback['code'].unique()
        
        # 获取这些股票的历史数据
        all_historical_data = []
        for code in stock_codes:
            # 转换为 akshare 格式
            ak_code = f'sh{code}' if code.startswith('6') else f'sz{code}'
            stock_data = self.data_loader.get_stock_daily(ak_code, start_date, latest_date)
            if stock_data is not None and not stock_data.empty:
                all_historical_data.append(stock_data)
        
        if all_historical_data:
            # 合并历史数据
            historical_data = pd.concat(all_historical_data, ignore_index=True)
            
            # 执行增量训练
            success = self.model.incremental_train(historical_data, self.feature_engineer)
            if success:
                print("增量训练成功！")
            else:
                print("增量训练失败！")
        else:
            print("无法获取足够的历史数据，增量训练失败！")
    
    def run_weekly_analysis(self):
        """执行周度分析, 包括增量训练"""
        print("开始执行周度分析...")
        
        # 执行增量训练
        self.run_incremental_training()
        
        # 生成周度报告
        feedback = self.data_loader.read_feedback()
        if feedback is not None and not feedback.empty:
            self.report_generator.generate_weekly_summary(feedback)
        
        print("周度分析执行完毕！")


def main():
    """主函数"""
    system = StockAnalysisSystem()
    
    # 解析命令行参数
    import argparse
    parser = argparse.ArgumentParser(description="Trae Quant Daily Analysis")
    parser.add_argument("--daily", action="store_true", help="Run daily analysis")
    parser.add_argument("--date", type=str, default=None, help="Specify date (YYYY-MM-DD)")
    parser.add_argument("--short_term", action="store_true", help="Enable ultra-short-term mode (14:30 buy, next day sell)")
    args = parser.parse_args()

    if args.daily:
        system.run_daily_analysis(date=args.date, short_term=args.short_term)


if __name__ == '__main__':
    main()
