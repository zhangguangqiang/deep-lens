# Deep Lens - 美股基本面分析助手设计文档

## 概述

Deep Lens 是一个个人使用的美股基本面分析 CLI 工具，使用 Python 构建，通过 yfinance 获取免费数据，提供估值分析、盈利能力、成长性、财务健康等多维度分析，并给出综合评分。

## 核心需求

- 目标市场：美股
- 分析方向：基本面分析为主
- 交互方式：CLI / 脚本工具
- 技术栈：Python + yfinance
- 数据源：yfinance（免费）

## 架构：模块化 CLI

```
deep-lens/
├── pyproject.toml
├── deep_lens/
│   ├── __init__.py
│   ├── cli.py              # CLI 入口 (typer)
│   ├── data/
│   │   ├── __init__.py
│   │   ├── fetcher.py      # yfinance 数据获取封装
│   │   └── cache.py        # SQLite 本地缓存
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── valuation.py    # 估值分析
│   │   ├── profitability.py # 盈利能力分析
│   │   ├── growth.py       # 成长性分析
│   │   ├── health.py       # 财务健康分析
│   │   └── comparator.py   # 同行对比
│   ├── report/
│   │   ├── __init__.py
│   │   ├── terminal.py     # rich 终端输出
│   │   └── export.py       # CSV 导出
│   └── models.py           # 数据模型 (pydantic)
├── tests/
└── data/
    └── cache.db
```

## 核心依赖

| 库 | 用途 |
|---|---|
| yfinance | 获取美股数据 |
| pandas | 数据处理与计算 |
| typer | CLI 框架 |
| rich | 终端美化输出 |
| pydantic | 数据模型验证 |
| sqlite3 | 内置缓存 |

## CLI 命令

| 命令 | 说明 |
|---|---|
| `deep-lens info AAPL` | 查看公司基本信息 |
| `deep-lens financials AAPL` | 查看财务数据 |
| `deep-lens valuation AAPL` | 估值分析 |
| `deep-lens compare AAPL MSFT GOOGL` | 同行对比 |
| `deep-lens report AAPL` | 生成完整分析报告 |

## 功能模块

### 1. 数据获取层 (data/)

- 股票基本信息：公司名称、行业、市值、股价
- 财务数据：损益表、资产负债表、现金流量表（年度 + 季度）
- 历史行情：价格趋势和波动率
- SQLite 本地缓存，设置合理过期时间避免重复请求

### 2. 分析引擎 (analysis/)

#### 估值分析 (valuation.py)
- PE、PB、PS、EV/EBITDA
- 与历史 5 年均值对比
- 与同行业中位数对比
- 输出：指标值 + "低估/合理/高估" 标签

#### 盈利能力 (profitability.py)
- ROE、ROA、净利润率、毛利率
- 最近 4-5 年趋势
- 输出：趋势表格 + 方向指示

#### 成长性 (growth.py)
- 营收 YoY 增长率、净利润 YoY 增长率
- 复合年增长率（CAGR）
- 最近 4-5 年趋势

#### 财务健康 (health.py)
- 资产负债率、流动比率、速动比率
- 自由现金流趋势
- 利息覆盖倍数

#### 同行对比 (comparator.py)
- 同行业公司关键指标横向对比

### 3. 综合评分体系

满分 10 分，加权计算：

| 维度 | 权重 |
|---|---|
| 估值合理性 | 25% |
| 盈利能力 | 25% |
| 成长性 | 30% |
| 财务健康 | 20% |

每个维度 1-10 分，基于指标值和趋势自动打分。评分规则透明，报告中展示每个维度的得分和依据。

### 4. 报告输出 (report/)

- rich 终端表格格式化输出
- 综合评分展示
- 可选 CSV 导出

## 数据流

```
用户输入 (CLI)
  → fetcher (yfinance) → cache (SQLite)
  → analysis 模块计算指标
  → report 模块格式化输出
  → 终端展示 / CSV 导出
```
