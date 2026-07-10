#import "@preview/cuti:0.4.0": show-cn-fakebold
#import "@preview/fontawesome:0.6.1": *
#import "modern-cv.typ": *

#show: show-cn-fakebold
#show: resume.with(
  author: (
    firstname: "吉惟",
    lastname: "张",
    address: "湖南省 湘潭市 雨湖区 XXXX",
    phone: "(+86) XXX-XXXX-XXXX",
    email: "XXXX@gmail.com",
    github: "XXXX",
    positions: (),
    birth: "1998/12/30",
  ),
  colored-headers: true,
  date: datetime.today().display(),
  language: "zh",
  paper-size: "a4",
  profile-picture: none,
  show-footer: false,
)

#let igithub(path, pub: false) = {
  fa-icon("github", fill: color-darkgray); " "; link(
    "https://github.com/iydon/" + path,
    "iydon/" + path,
  )
  if not pub { "*" }
}
#let badge(txt, bg: rgb("#e1e1e1"), fg: black, r: 3pt) = {
  box(radius: r, fill: bg, txt)
}
#let badges(text, gap: 5pt, ..args) = {
  let text = repr(text)
  let text = if text.starts-with("[") and text.ends-with("]") {
    text.slice(1, text.len() - 1)
  } else { text }
  for name in text.split(",") {
    badge(name.trim(), ..args)
    h(gap)
  }
}


= #fa-icon("school") 履历背景

#resume-entry(
  title: "湘潭大学 | 数学系 | 理学学士",
  location: "湖南省湘潭市",
  date: "2023/09 - 2027/06",
  description: "GPA: 3.56 / 4.00",
)
#resume-item[
  - 美国大学生数学建模竞赛，Honorable Mention #h(1fr) 线上 #h(1mm) 2019/02
]


= #fa-icon("server") 技术技能

#v(0.5em)

#resume-item[
  - *编程语言*：
    - 精通 Python：103,124+ 行高质量代码，精通类型标注、虚拟环境管理、工程化部署，无未经审计的 AI 生成代码
  - *数据分析与可视化*：
    - 熟练使用 Pandas、NumPy、SciPy、Scikit-learn 进行数据处理与建模；Matplotlib、Seaborn 进行统计可视化
    - 掌握假设检验（t检验、ANOVA、卡方检验、Mann-Whitney U）、回归分析、聚类分析（K-Means、层次聚类）、PCA降维等统计方法
    - 熟悉 RFM 客户分群模型、时间序列分解、相关性分析等多维度业务分析方法论
  - *英语水平*：CET4-566、CET6-509；适应全英文教学环境，熟练读写、查询英文资料
]


= #fa-icon("tasks") 项目经历

#resume-entry(
  title: badges[数据分析, 可视化] + "电商客户行为多维度数据分析",
  location: igithub("ecommerce-analysis", pub: false) + "  |  2025/09 - 2025/12",
)
#resume-item[
  - 基于合成电商交易数据集（15,000 条订单，3,000 名客户，10 个品类），覆盖 2023-2025 三年全周期数据，构建包含收入、利润、退货率、渠道、区域、客户画像等 15+ 维度特征的分析框架
  - 综合运用 6 类统计检验方法验证业务假设：单因素 ANOVA（品类间收入差异显著性 p < 0.001）、独立样本 t 检验（工作日 vs 周末订单价值）、卡方检验（退货率与区域独立性）、Mann-Whitney U 检验（性别间消费差异）、Pearson 相关分析（价格与销量相关性）、PCA 主成分降维（前 3 维累计解释方差 86.9%）
  - 生成 13 幅专业统计图表：
    - *热力图*：特征相关性矩阵热力图、区域月度收入地理热力图、品类季度利润热力图、品类×区域退货率交叉热力图
    - *箱线图与小提琴图*：品类利润率分布对比，揭示电子产品利润率中位数最高（55%）而图书最低（38%）的品类结构差异
    - *散点图与回归线*：价格-销量关系散点图（Pearson r = -0.41），按品类分层展示差异化弹性
    - *时序折线与面积图*：月度收入与利润双轴趋势图，显示 2023-2025 三年复合增长率约 14.7%
    - *饼图与环形图*：渠道收入占比与订单量占比对比，Web 渠道贡献 35% 收入，移动端占 30%
    - *直方图与 KDE*：客户年龄分布及按年龄的平均消费趋势（三次多项式拟合）
    - *聚类散点图*：RFM 客户分群（K-Means, k=4），识别出 VIP 客户群（318 人，人均消费 $1,809）与流失高风险客户群
    - *系统树图*：Ward 层次聚类对品类进行分组，揭示高利润-低退货与低利润-高退货两大品类簇
    - *柱状图*：按品类的退货率对比、按星期几的收入分析（周末平均订单价值 $175 vs 工作日 $172）
  - 结论形成可落地的业务建议：建议对退货率超过 12% 的服装品类实施尺码推荐优化；针对 RFM 识别的 At-Risk 客户群设计定向召回策略；利用季节性与周期性规律优化促销时间窗口
]

#resume-entry(
  title: badges[AI, 教育] + "CourseForge 课程自动化生成系统",
  location: igithub("courseforge3", pub: false) + "  |  2026/02 - 2026/06",
)
#resume-item[
  - 基于 OpenCode + DeepSeek v4pro 底座构建 Harness Engineering 流水线，根据课程大纲自动生成教师讲义、可运行实战案例、授课课件（使用 LaTeX Beamer / gpt-image-2 双技术栈）、逐字稿，使用 uv 与 bun 管理依赖
  - 经历三代迭代：v1 基于 RAG，向量化使用 Qwen3-Embedding / Qwen3-VL-Embedding，v2 手写 Coding Agent 范式，v3 以 OpenCode 替代 Agent 架构，省去知识库维护成本并显著提升实战案例生成质量
  - 集成 VoxCPM2 与 Qwen3-TTS 音色克隆框架，支持自动生成音色迁移后的授课音频并录制课程视频
]

#resume-entry(
  title: badges[AI, RAG, 爬虫] + "KaggleRAG 数据集智能检索",
  location: igithub("data-rag", pub: false) + "  |  2025/12 - 2026/03",
)
#resume-item[
  - 构建基于 RAG 的 Kaggle 语义检索系统，以向量化存储与语义检索替代关键词搜索，精准定位实战案例与代码片段
  - 编写自动化爬虫采集多源数据，标准化处理后上传至 IMA 平台构建共享知识库 iData：
    - Datawhale：来自 GitHub 开源教程文档，涵盖深度学习、AI 大模型等方向，可辅助知识点检索、学习路线制定
    - Kaggle：收录 2015–2025 年间 2000+ 数据集与 7000+ Notebook，覆盖数据分析资源，可快速检索数据与思路
    - HuggingFace：收录 2021–2026 年间 2986 个热门数据集文档页，涵盖 NLP、CV、金融、法律、医疗等方向
]
