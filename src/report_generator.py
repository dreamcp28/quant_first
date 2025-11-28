# 报告生成模块

import os
from datetime import datetime
from .config import OUTPUT_DIR, get_formatted_date

class ReportGenerator:
    def __init__(self):
        self.output_dir = OUTPUT_DIR
    
    def generate_daily_report(self, date, market_status, stock_results):
        """生成每日报告"""
        # 创建报告文件名
        report_filename = f"daily_report_{date.replace('-', '')}.md"
        report_path = os.path.join(self.output_dir, report_filename)
        
        # 生成报告内容
        report_content = self._generate_report_content(date, market_status, stock_results)
        
        # 写入报告文件
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        return report_path
    
    def _generate_report_content(self, date, market_status, stock_results):
        """生成报告内容"""
        # 报告标题
        content = f"# 超短线微涨股推荐 - {date} 14:30\n\n"
        
        # 市场状态
        market_status_emoji = {
            'safe': '🟢 安全',
            'cautious': '🟡 谨慎',
            'pause': '🔴 暂停'
        }
        
        market_desc = market_status_emoji.get(market_status, '🟡 谨慎')
        content += f"## 市场状态：{market_desc}\n\n"
        
        # 推荐标的
        recommended_stocks = [stock for stock in stock_results if stock['suggestion'] == '推荐']
        
        if market_status == 'pause':
            content += "### ⚠️ 暂停操作\n"
            content += "当前市场出现系统性风险，建议暂停所有操作。\n\n"
        elif recommended_stocks:
            content += f"### ✅ 推荐标的（共 {len(recommended_stocks)} 只）\n\n"
            
            # 按预测概率排序
            recommended_stocks.sort(key=lambda x: x['probability'], reverse=True)
            
            for i, stock in enumerate(recommended_stocks, 1):
                content += f"#### {i}. {stock['code'].replace('sh', '').replace('sz', '')} {stock['name']}\n"
                content += f"- 次日涨幅 >1% 的概率：**{stock['probability']:.1%}**\n"
                content += f"- 预期收益率：**{stock['expected_return']:.2f}%**\n"
                content += f"- Top3驱动因子：{', '.join(stock['driving_factors'])}\n"
                content += f"- 操作建议：{stock['operation_suggestion']}\n\n"
        else:
            content += "### ❌ 无推荐标的\n"
            content += "当前没有符合条件的股票，建议观望。\n\n"
        
        # 所有分析股票列表
        content += f"### 📊 全量分析股票（共 {len(stock_results)} 只）\n\n"
        content += "| 股票代码 | 股票名称 | 预测概率 | 预期收益 | 操作建议 |\n"
        content += "|---------|---------|---------|---------|---------|\n"
        
        for stock in sorted(stock_results, key=lambda x: x['probability'], reverse=True):
            content += f"| {stock['code'].replace('sh', '').replace('sz', '')} | {stock['name']} | {stock['probability']:.1%} | {stock['expected_return']:.2f}% | {stock['suggestion']} |\n"
        
        content += "\n"
        
        # 风险提示
        content += "## 🛡️ 风险提示\n"
        content += "1. 本报告仅供参考，不构成任何投资建议。\n"
        content += "2. 市场有风险，投资需谨慎。\n"
        content += "3. 请严格执行止损策略，控制仓位。\n\n"
        
        # 报告生成时间
        content += f"*报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n"
        
        return content
    
    def generate_weekly_summary(self, feedback_data):
        """生成周度总结报告"""
        # 简单实现：统计反馈数据
        if feedback_data is None or feedback_data.empty:
            return None
        
        # 计算本周数据
        today = datetime.now()
        week_start = today - pd.Timedelta(days=today.weekday())
        week_feedback = feedback_data[pd.to_datetime(feedback_data['date']) >= week_start]
        
        if week_feedback.empty:
            return None
        
        # 计算胜率
        total_trades = len(week_feedback)
        winning_trades = len(week_feedback[week_feedback['actual_return'] >= 1.0])
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        # 计算平均收益率
        avg_return = week_feedback['actual_return'].mean()
        
        # 生成报告
        report_filename = f"weekly_summary_{today.strftime('%Y%m%d')}.md"
        report_path = os.path.join(self.output_dir, report_filename)
        
        content = f"# 周度操作总结 - {week_start.strftime('%Y-%m-%d')} 至 {today.strftime('%Y-%m-%d')}\n\n"
        content += f"## 基本统计\n"
        content += f"- 总交易次数：{total_trades}\n"
        content += f"- 盈利次数：{winning_trades}\n"
        content += f"- 胜率：**{win_rate:.1%}**\n"
        content += f"- 平均收益率：**{avg_return:.2f}%**\n\n"
        
        content += "## 交易明细\n"
        content += "| 日期 | 股票代码 | 股票名称 | 买入价 | 实际收益率 |\n"
        content += "|------|---------|---------|-------|----------|\n"
        
        for _, row in week_feedback.iterrows():
            content += f"| {row['date']} | {row['code']} | - | {row['bought']} | {row['actual_return']:.2f}% |\n"
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return report_path

    # 在 ReportGenerator 类中新增
    def save_prediction_snapshot(self, date_str, stock_results):
        """保存当日预测快照，用于次日打标签"""
        import os
        from src.config import DATA_DIR
        
        records = []
        for res in stock_results:
            records.append({
                'date': date_str.replace('-', ''),
                'code': res['code'],
                'name': res['name'],
                'probability': float(res['probability']),
                'expected_return': float(res['expected_return']),
                'suggestion': res['suggestion'],
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
        
        df = pd.DataFrame(records)
        pred_file = os.path.join(DATA_DIR, f"predictions_{date_str.replace('-', '')}.csv")
        df.to_csv(pred_file, index=False, encoding='utf-8-sig')
