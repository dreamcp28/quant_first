# src/labeler.py
import os
import pandas as pd
from datetime import datetime, timedelta
from src.config import DATA_DIR

class Labeler:
    def __init__(self, data_loader):
        self.data_loader = data_loader

    def label_yesterday_predictions(self, today_date_str):
        """
        为昨天的预测打上真实次日收益率标签
        :param today_date_str: 'YYYY-MM-DD'
        """
        try:
            # 计算昨日日期（格式 YYYYMMDD）
            today_dt = pd.to_datetime(today_date_str)
            yesterday_dt = today_dt - timedelta(days=1)
            yesterday_str = yesterday_dt.strftime('%Y%m%d')
            
            pred_file = os.path.join(DATA_DIR, f"predictions_{yesterday_str}.csv")
            if not os.path.exists(pred_file):
                print(f"[Labeler] 未找到预测文件: {pred_file}")
                return
            
            preds = pd.read_csv(pred_file)
            if preds.empty:
                return
            
            labeled_records = []
            for _, row in preds.iterrows():
                code = row['code']
                name = row['name']
                
                # 获取昨日收盘价（T-1）
                hist_y = self.data_loader.get_stock_daily(code, yesterday_str, yesterday_str)
                # 获取今日收盘价（T）
                today_ymd = today_date_str.replace('-', '')
                hist_t = self.data_loader.get_stock_daily(code, today_ymd, today_ymd)
                
                real_return = None
                is_valid = False
                
                if (hist_y is not None and not hist_y.empty and 
                    hist_t is not None and not hist_t.empty):
                    close_y = hist_y.iloc[0]['close']
                    close_t = hist_t.iloc[0]['close']
                    if close_y > 0:
                        real_return = (close_t / close_y - 1) * 100  # 百分比
                        is_valid = True
                
                # 定义“成功”：次日收益 > 2%（可配置）
                is_success = real_return > 2.0 if real_return is not None else False
                
                labeled_records.append({
                    'date': yesterday_str,
                    'code': code,
                    'name': name,
                    'probability': row['probability'],
                    'expected_return': row['expected_return'],
                    'real_return': real_return,
                    'is_success': is_success,
                    'is_valid': is_valid,
                    'label_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
            
            if not labeled_records:
                return
            
            # 合并到 feedback.csv
            feedback_path = os.path.join(DATA_DIR, "feedback.csv")
            new_df = pd.DataFrame(labeled_records)
            
            if os.path.exists(feedback_path):
                existing = pd.read_csv(feedback_path)
                combined = pd.concat([existing, new_df], ignore_index=True)
            else:
                combined = new_df
            
            # 去重（按 date + code）
            combined.drop_duplicates(subset=['date', 'code'], keep='last', inplace=True)
            combined.sort_values('date', inplace=True)
            combined.to_csv(feedback_path, index=False, encoding='utf-8-sig')
            
            success_count = new_df['is_success'].sum()
            total_valid = new_df['is_valid'].sum()
            print(f"✅ [Labeler] 已为 {len(new_df)} 只股票打标签，其中 {success_count}/{total_valid} 成功（收益>2%）")
            
        except Exception as e:
            print(f"[Labeler] 打标签出错: {e}")
