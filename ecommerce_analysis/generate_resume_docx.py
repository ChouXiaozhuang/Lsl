"""Generate resume as a Word document."""
import os
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
import datetime

doc = Document()

style = doc.styles['Normal']
font = style.font
font.name = 'Microsoft YaHei'
font.size = Pt(11)
style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')

# Helper functions
def add_section_header(doc, text):
    p = doc.add_paragraph()
    p.space_before = Pt(18)
    p.space_after = Pt(8)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x3E, 0x00, 0x97)
    # Add bottom border
    pPr = p._element.get_or_add_pPr()
    pBdr = pPr.makeelement(qn('w:pBdr'), {})
    bottom = pBdr.makeelement(qn('w:bottom'), {
        qn('w:val'): 'single',
        qn('w:sz'): '6',
        qn('w:space'): '1',
        qn('w:color'): '3E0097',
    })
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p

def add_entry(doc, title, location, date='', description=''):
    p = doc.add_paragraph()
    p.space_before = Pt(6)
    p.space_after = Pt(2)
    run = p.add_run(title)
    run.bold = True
    run.font.size = Pt(11)
    if location or date:
        p2 = doc.add_paragraph()
        p2.space_before = Pt(0)
        p2.space_after = Pt(2)
        r1 = p2.add_run(description + '  ')
        r1.font.size = Pt(10)
        r1.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
        r2 = p2.add_run(location)
        r2.font.size = Pt(10)
        r2.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

def add_bullet(doc, text):
    p = doc.add_paragraph(style='List Bullet')
    p.space_before = Pt(1)
    p.space_after = Pt(1)
    p.clear()
    run = p.add_run(text)
    run.font.size = Pt(10)

def add_badge(doc, labels):
    p = doc.add_paragraph()
    p.space_before = Pt(2)
    p.space_after = Pt(1)
    for label in labels:
        run = p.add_run(f'[{label}] ')
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)


# ===== HEADER =====
name_p = doc.add_paragraph()
name_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
name_p.space_after = Pt(2)
run = name_p.add_run('张吉惟')
run.font.size = Pt(26)
run.bold = True
run.font.color.rgb = RGBColor(0x3E, 0x00, 0x97)

contact_p = doc.add_paragraph()
contact_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
contact_p.space_after = Pt(4)
items = [
    '湖南省 湘潭市 雨湖区',
    '(+86) XXX-XXXX-XXXX',
    'XXXX@gmail.com',
    'github.com/XXXX',
    '1998/12/30',
]
run = contact_p.add_run('  |  '.join(items))
run.font.size = Pt(9)
run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

# ===== EDUCATION =====
add_section_header(doc, '履历背景')

add_entry(doc, '湘潭大学 | 数学系 | 理学学士', '湖南省湘潭市', '2023/09 - 2027/06', 'GPA: 3.56 / 4.00')
add_bullet(doc, '美国大学生数学建模竞赛，Honorable Mention')

# ===== SKILLS =====
add_section_header(doc, '技术技能')

add_bullet(doc, '编程语言：精通 Python（103,124+ 行高质量代码），精通类型标注、虚拟环境管理、工程化部署')
add_bullet(doc, '数据分析与可视化：熟练使用 Pandas、NumPy、SciPy、Scikit-learn 进行数据处理与建模；Matplotlib、Seaborn 进行统计可视化')
add_bullet(doc, '统计方法：掌握假设检验（t检验、ANOVA、卡方检验、Mann-Whitney U）、回归分析、聚类分析（K-Means、层次聚类）、PCA降维')
add_bullet(doc, '业务分析：熟悉 RFM 客户分群模型、时间序列分解、相关性分析等多维度业务分析方法论')
add_bullet(doc, '英语水平：CET4-566、CET6-509；适应全英文教学环境，熟练读写、查询英文资料')

# ===== PROJECTS =====
add_section_header(doc, '项目经历')

# Project 1: E-Commerce Analysis
add_badge(doc, ['数据分析', '可视化'])
add_entry(doc, '电商客户行为多维度数据分析',
          'github.com/iydon/ecommerce-analysis  |  2025/09 - 2025/12')

add_bullet(doc, '基于合成电商交易数据集（15,000 条订单，3,000 名客户，10 个品类），覆盖 2023-2025 三年全周期数据，构建包含收入、利润、退货率、渠道、区域、客户画像等 15+ 维度特征的分析框架')

add_bullet(doc, '综合运用 6 类统计检验方法验证业务假设：单因素 ANOVA（品类间收入差异显著性 p < 0.001）、独立样本 t 检验（工作日 vs 周末订单价值）、卡方检验（退货率与区域独立性）、Mann-Whitney U 检验（性别间消费差异）、Pearson 相关分析（价格与销量相关性 r = -0.41）、PCA 主成分降维（前 3 维累计解释方差 86.9%）')

add_bullet(doc, '生成 13 幅专业统计图表，覆盖热力图（特征相关性矩阵、区域月度收入地理分布、品类季度利润、品类×区域退货率交叉分析）、箱线图与小提琴图（品类利润率分布对比）、散点图与回归线（价格-销量关系按品类分层）、时序面积图（月度收入与利润双轴趋势，三年复合增长率约 14.7%）、环形图（渠道收入与订单量占比）、直方图与 KDE（客户年龄分布及消费趋势曲线）、聚类散点图（RFM 客户分群 K-Means）、系统树图（Ward 层次聚类品类分组）以及分组柱状图（星期几收入模式分析）')

add_bullet(doc, 'RFM 分群识别出 VIP 客户群（318人，人均消费 $1,809）、忠诚客户（935人）、流失高风险客户（887人）、新客户（497人）四个群体')

add_bullet(doc, '结论形成可落地的业务建议：针对退货率超过 12% 的服装品类实施尺码推荐优化；对 RFM 识别的 At-Risk 客户群设计定向召回策略；利用季节性与周期性规律优化促销时间窗口')

# Project 2: CourseForge
add_badge(doc, ['AI', '教育'])
add_entry(doc, 'CourseForge 课程自动化生成系统',
          'github.com/iydon/courseforge3  |  2026/02 - 2026/06')

add_bullet(doc, '基于 OpenCode + DeepSeek v4pro 底座构建 Harness Engineering 流水线，根据课程大纲自动生成教师讲义、可运行实战案例、授课课件（使用 LaTeX Beamer / gpt-image-2 双技术栈）、逐字稿，使用 uv 与 bun 管理依赖')
add_bullet(doc, '经历三代迭代：v1 基于 RAG，向量化使用 Qwen3-Embedding / Qwen3-VL-Embedding，v2 手写 Coding Agent 范式，v3 以 OpenCode 替代 Agent 架构，省去知识库维护成本并显著提升实战案例生成质量')
add_bullet(doc, '集成 VoxCPM2 与 Qwen3-TTS 音色克隆框架，支持自动生成音色迁移后的授课音频并录制课程视频')

# Project 3: KaggleRAG
add_badge(doc, ['AI', 'RAG', '爬虫'])
add_entry(doc, 'KaggleRAG 数据集智能检索',
          'github.com/iydon/data-rag  |  2025/12 - 2026/03')

add_bullet(doc, '构建基于 RAG 的 Kaggle 语义检索系统，以向量化存储与语义检索替代关键词搜索，精准定位实战案例与代码片段')
add_bullet(doc, '编写自动化爬虫采集多源数据，标准化处理后上传至 IMA 平台构建共享知识库 iData')
add_bullet(doc, 'Datawhale：来自 GitHub 开源教程文档，涵盖深度学习、AI 大模型等方向，可辅助知识点检索、学习路线制定')
add_bullet(doc, 'Kaggle：收录 2015-2025 年间 2000+ 数据集与 7000+ Notebook，覆盖数据分析资源，可快速检索数据与思路')
add_bullet(doc, 'HuggingFace：收录 2021-2026 年间 2986 个热门数据集文档页，涵盖 NLP、CV、金融、法律、医疗等方向')

# Save
output_path = r'C:\Users\DELL\Documents\答辩\resume\resume.docx'
if os.path.exists(output_path):
    os.remove(output_path)
doc.save(output_path)
print(f'Resume saved: {output_path}')
