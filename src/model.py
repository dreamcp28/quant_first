# src/model.py
import os
import pickle
import numpy as np
import pandas as pd
import xgboost as xgb
from datetime import datetime
from src.config import MODEL_DIR, ensure_dir

class StockPredictionModel:
    def __init__(self):
        self.model = None
        self.feature_columns = None  # 记录训练时的特征顺序
        self.is_trained = False
        ensure_dir(MODEL_DIR)
        self.model_path = os.path.join(MODEL_DIR, "stock_model_v2.pkl")

    def create_train_data(self, historical_data, feature_engineer):
        """
        从历史数据生成训练样本（X, y）
        :param historical_data: DataFrame，包含 code, date, close 等
        :param feature_engineer: FeatureEngineer 实例
        :return: X (DataFrame), y (np.array)
        """
        print("[Model] 开始构建训练数据...")
        X_list, y_list = [], []
        
        # 按股票分组处理
        for code in historical_data['code'].unique():
            stock_df = historical_data[historical_data['code'] == code].copy()
            if len(stock_df) < 10:
                continue
            
            stock_df = stock_df.sort_values('date')
            dates = stock_df['date'].tolist()
            
            # 为每个交易日（除最后3天）生成样本
            for i in range(len(dates) - 3):
                date = dates[i]
                try:
                    # 获取未来3日收益作为标签
                    close_today = stock_df.iloc[i]['close']
                    close_future = stock_df.iloc[i + 3]['close']
                    future_return = (close_future / close_today - 1) * 100
                    
                    # 标签：未来3日收益 > 5%？
                    label = 1 if future_return > 5.0 else 0
                    
                    # 提取当日特征（需 data_loader，此处简化）
                    features = feature_engineer.calculate_features_for_training(
                        code=code,
                        date=date,
                        stock_data=stock_df.iloc[:i+1],
                        market_data=None  # 可扩展
                    )
                    
                    if features and isinstance(features, dict):
                        features['code'] = code
                        features['date'] = date
                        features['label'] = label
                        X_list.append(features)
                        y_list.append(label)
                        
                except Exception as e:
                    continue
        
        if not X_list:
            return None, None
        
        df = pd.DataFrame(X_list)
        feature_cols = [col for col in df.columns if col not in ['code', 'date', 'label']]
        X = df[feature_cols]
        y = np.array(y_list)
        
        print(f"[Model] 构建完成：{len(X)} 条样本，{len(feature_cols)} 个特征")
        self.feature_columns = feature_cols
        return X, y

    def train_initial_model(self, X, y):
        """训练初始模型"""
        if X is None or y is None or len(X) == 0:
            return False
        
        print("[Model] 训练初始 XGBoost 模型...")
        self.model = xgb.XGBClassifier(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            eval_metric='logloss'
        )
        self.model.fit(X, y)
        self.is_trained = True
        self.feature_columns = X.columns.tolist()
        self.save_model()
        print("[Model] 初始训练完成！")
        return True

    def incremental_train(self, historical_data=None, feature_engineer=None):
        """
        使用 feedback.csv 中的真实交易结果进行微调
        """
        feedback_path = os.path.join("data", "feedback.csv")
        if not os.path.exists(feedback_path):
            print("[Model] 无反馈数据，跳过增量训练")
            return False
        
        feedback = pd.read_csv(feedback_path)
        feedback = feedback[feedback['is_valid'] == True]
        if feedback.empty:
            return False
        
        # 只取最近45天的有效样本
        feedback['date_dt'] = pd.to_datetime(feedback['date'], format='%Y%m%d')
        cutoff = pd.Timestamp.today() - pd.Timedelta(days=45)
        recent = feedback[feedback['date_dt'] >= cutoff].copy()
        
        if recent.empty:
            return False
        
        X_list, y_list = [], []
        print(f"[Model] 准备用 {len(recent)} 条真实样本进行微调...")
        
        for _, row in recent.iterrows():
            try:
                # 重新提取该日特征（关键：必须与预测时一致）
                features = feature_engineer.get_features_by_date(
                    code=row['code'],
                    date=row['date']
                )
                if features and isinstance(features, dict):
                    # 移除非特征字段
                    clean_feat = {
                        k: v for k, v in features.items()
                        if k not in ['code', 'date', 'name', 'timestamp']
                    }
                    # 对齐特征列（防止新增/缺失特征）
                    aligned_feat = {}
                    for col in self.feature_columns or []:
                        aligned_feat[col] = clean_feat.get(col, 0)
                    X_list.append(aligned_feat)
                    y_list.append(1 if row['is_success'] else 0)
            except Exception as e:
                continue  # 跳过异常样本
        
        if len(X_list) < 10:
            print("[Model] 有效样本不足（<10），跳过训练")
            return False
        
        X = pd.DataFrame(X_list)
        y = np.array(y_list)
        
        # 如果是首次微调但无主模型，则回退到初始训练
        if self.model is None:
            print("[Model] 未加载主模型，执行初始训练...")
            return self.train_initial_model(X, y)
        
        # 增量训练：使用已有模型作为起点
        print("[Model] 执行 XGBoost 增量微调...")
        self.model.fit(X, y, xgb_model=self.model, verbose=False)
        self.save_model()
        acc = self.model.score(X, y)
        print(f"✅ 增量训练完成！样本准确率: {acc:.2%}")
        return True

    def predict(self, feature_df):
        """预测上涨概率"""
        if self.model is None:
            # 未训练时返回默认值
            return 0.5
        
        # 对齐特征列
        if self.feature_columns:
            feature_df = feature_df.reindex(columns=self.feature_columns, fill_value=0)
        
        proba = self.model.predict_proba(feature_df)[:, 1]
        return float(proba[0]) if len(proba) > 0 else 0.5

    def calculate_expected_return(self, probability, feature_df):
        """估算预期收益（简化版）"""
        # 可根据概率映射：0.6 → 2%, 0.8 → 5% 等
        if probability > 0.8:
            return 5.0
        elif probability > 0.7:
            return 3.0
        elif probability > 0.6:
            return 1.5
        else:
            return 0.0

    def explain_predictions(self, feature_df):
        """使用 SHAP 解释预测（简化返回 top3 因子）"""
        try:
            import shap
            explainer = shap.TreeExplainer(self.model)
            shap_values = explainer.shap_values(feature_df)
            feature_names = feature_df.columns
            # 获取绝对值最大的前3个特征
            idxs = np.argsort(-np.abs(shap_values[0]))[:3]
            factors = [feature_names[i] for i in idxs]
            return factors
        except Exception:
            return ["资金流入", "技术形态", "市场情绪"]  # 默认解释

    def load_model(self):
        """加载已保存的模型"""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                data = pickle.load(f)
                self.model = data['model']
                self.feature_columns = data['feature_columns']
                self.is_trained = True
            print(f"[Model] 已加载模型: {self.model_path}")
            return True
        else:
            print("[Model] 未找到已保存模型")
            return False

    def save_model(self):
        """保存模型"""
        data = {
            'model': self.model,
            'feature_columns': self.feature_columns,
            'saved_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        with open(self.model_path, 'wb') as f:
            pickle.dump(data, f)
        print(f"[Model] 模型已保存至: {self.model_path}")