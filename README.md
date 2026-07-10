# Lsl - 简历与数据分析项目集

个人简历与电商客户行为多维度数据分析项目，包含自动化图表生成和 Word 文档输出。

## 项目结构

```
├── run.bat / run.ps1          # 一键运行脚本
├── resume/                    # 简历模块
│   ├── main.typ               # Typst 简历源文件
│   ├── modern-cv.typ          # 简历模板（Awesome-CV 风格）
│   └── lang.toml              # 多语言配置
├── ecommerce_analysis/        # 数据分析项目
│   ├── analysis.py            # 数据分析主脚本（生成 13 幅统计图表）
│   ├── generate_resume_docx.py   # 简历 Word 文档生成器
│   ├── generate_report_docx.py   # 分析报告 Word 文档生成器
│   ├── pyproject.toml         # 项目配置与依赖声明
│   ├── image/                 # 生成的统计图表（13 幅）
│   └── analysis_report.docx   # 数据分析报告（Word）
└── .gitignore
```

## 快速开始

### 环境要求

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) 包管理器

### 一键运行

```bash
# 双击 run.bat 或执行
powershell -ExecutionPolicy Bypass -File run.ps1
```

脚本自动执行：
1. 检查 uv 环境
2. 同步项目依赖（`uv sync`）
3. 运行数据分析生成 13 幅统计图表
4. 生成简历和分析报告的 Word 文档

### 单独运行

```bash
cd ecommerce_analysis

# 运行数据分析
uv run python analysis.py

# 生成简历 Word 文档
uv run python generate_resume_docx.py

# 生成分析报告 Word 文档
uv run python generate_report_docx.py
```

## 数据分析项目概要

基于 15,000 条电商交易数据的多维度探索性分析，覆盖 2023-2025 三年周期。

### 统计方法（8 种）

| 方法 | 用途 |
|------|------|
| 单因素 ANOVA | 品类间收入差异显著性 |
| 独立样本 t 检验 | 工作日 vs 周末订单价值 |
| 卡方检验 | 退货率与区域独立性 |
| Mann-Whitney U | 性别间消费差异 |
| Pearson 相关 | 价格与销量相关性 |
| PCA 降维 | 品类特征主成分分析 |
| K-Means 聚类 | RFM 客户价值分群 |
| Ward 层次聚类 | 品类相似性分组 |

### 统计图表（13 幅）

热力图、箱线图、小提琴图、散点图与回归线、时序面积图、环形图、直方图与 KDE、聚类散点图、系统树图、柱状图等。

### 技术栈

| 组件 | 技术 |
|------|------|
| 语言 | Python 3.14 |
| 依赖管理 | uv |
| 数据处理 | Pandas, NumPy |
| 可视化 | Matplotlib, Seaborn |
| 统计分析 | SciPy |
| 机器学习 | Scikit-learn |
| 文档生成 | python-docx |
| 简历排版 | Typst |

## 简历模块

简历基于 Awesome-CV 风格的 Typst 模板，包含教育背景、技术技能和 3 个项目经历。支持通过 Typst 编译器导出 PDF。

## 许可证

Private repository.
