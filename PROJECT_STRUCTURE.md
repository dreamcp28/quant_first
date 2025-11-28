# 高胜率超短线股票辅助分析系统 - 项目结构

## 项目概述
该系统是一个基于Python的股票辅助分析工具，用于超短线股票推荐和分析。

## 项目目录结构

```
trae_quant/
├── data/                    # 数据目录
│   ├── feedback.csv         # 用户反馈数据
│   └── watchlist.csv        # 自选股列表
├── output/                  # 输出目录（自动生成）
│   └── daily_report_*.md    # 每日分析报告
├── src/                     # 源代码目录
│   ├── __pycache__/         # Python编译缓存
│   ├── config.py            # 配置文件
│   ├── data_loader.py       # 数据加载模块
│   ├── feature_engineering.py  # 特征工程模块
│   ├── model.py             # 模型模块
│   ├── report_generator.py  # 报告生成模块
│   └── risk_control.py      # 风险控制模块
│   ├── test/                # 测试目录
├── main.py                  # 主程序入口
├── requirements.txt         # 项目依赖
└── PROJECT_STRUCTURE.md     # 项目结构说明
```

## 核心功能模块说明

### 1. 数据加载模块 (data_loader.py)
- 自选股读取与处理
- 股票日线数据获取
- 股票分钟级数据获取
- 资金流向数据获取
- 市场行情数据获取
- 新闻数据获取（多来源）
  - 公司公告（AKShare stock_announcement）
  - 新浪财经新闻（AKShare stock_news_sina）
  - 东方财富股吧热帖（AKShare stock_guba_em）
  - 雪球网新闻（AKShare stock_news_xueqiu）

### 2. 特征工程模块 (feature_engineering.py)
- 尾盘动能特征计算
- 技术指标特征计算
- 资金流向特征计算
- 舆情得分计算
- 市场特征计算

### 3. 模型模块 (model.py)
- 模型加载与保存
- 训练数据创建
- 初始模型训练
- 增量模型训练
- 预测与概率计算
- SHAP值解释
- 预期收益计算

### 4. 风险控制模块 (risk_control.py)
- 市场状态判断
- 风险等级评估
- 交易建议生成
- 止损止盈计算

### 5. 报告生成模块 (report_generator.py)
- 每日分析报告生成
- 周度总结报告生成

## 数据获取说明

### 爬虫工具
- **核心工具**：AKShare库（Python金融数据接口库）
- **版本要求**：akshare>=1.10.0

### 数据获取渠道

#### 1. 股票基础数据
- 日线数据：AKShare stock_zh_a_hist接口
- 分钟级数据：AKShare stock_zh_a_minute接口
- 资金流向：AKShare stock_individual_fund_flow接口
- 市场行情：AKShare stock_zh_a_spot_em接口

#### 2. 新闻信息获取
目前支持4种新闻来源：

| 来源名称 | 接口名称 | 新闻类型 | 数据内容 |
|---------|---------|---------|---------|
| 上市公司公告 | ak.stock_announcement | 公告 | 公司发布的正式公告信息 |
| 新浪财经新闻 | ak.stock_news_sina | 财经新闻 | 新浪财经发布的股票相关新闻 |
| 东方财富股吧 | ak.stock_guba_em | 股吧热帖 | 东方财富股吧的热门讨论帖子 |
| 雪球网 | ak.stock_news_xueqiu | 雪球新闻 | 雪球网发布的股票相关资讯 |

### 板块相关信息
目前系统暂未直接获取板块相关信息，后续可考虑添加：
- 股票所属板块查询
- 板块行情数据获取
- 板块资金流向分析

## 技术栈

| 技术/库 | 版本要求 | 用途 |
|---------|---------|------|
| Python | 3.9+ | 开发语言 |
| AKShare | >=1.10.0 | 金融数据获取 |
| pandas | >=2.0.0 | 数据处理与分析 |
| numpy | >=1.24.0 | 数值计算 |
| LightGBM | >=4.0.0 | 机器学习模型 |
| SHAP | >=0.44.0 | 模型解释 |
| ta | >=0.10.0 | 技术指标计算 |
| APScheduler | >=3.10.0 | 定时任务调度 |
| scipy | >=1.10.0 | 科学计算 |

## 使用说明

### 安装依赖
```bash
pip3 install -r requirements.txt --break-system-packages
```

### 配置自选股
编辑 `data/watchlist.csv` 文件，添加需要分析的股票：
```csv
code,name
600519,贵州茅台
000858,五粮液
600036,招商银行
```

### 运行分析

#### 执行每日分析
```bash
# 使用当前日期
python3 main.py --daily

# 指定日期（格式：YYYYMMDD）
python3 main.py --daily --date 20241127
```

#### 执行初始模型训练
```bash
python3 main.py --train
```

#### 执行周度分析
```bash
python3 main.py --weekly
```

## 后续优化方向

1. **增加板块分析功能**
2. **优化新闻情感分析**
3. **增加实时监控功能**
4. **优化模型训练策略**
5. **增加可视化界面**
6. **支持更多新闻来源**

## 注意事项

- 系统依赖网络连接获取实时数据
- 首次运行需要训练初始模型
- 分析结果仅供参考，不构成投资建议
- 建议在每日14:25-14:30运行分析