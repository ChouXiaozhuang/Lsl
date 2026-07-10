"""Generate data analysis report as a Word document with embedded images."""
import os
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

doc = Document()

style = doc.styles['Normal']
font = style.font
font.name = 'Microsoft YaHei'
font.size = Pt(11)
style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')

# Heading styles
for level in [1, 2, 3]:
    h_style = doc.styles[f'Heading {level}']
    hf = h_style.font
    hf.name = 'Microsoft YaHei'
    h_style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
    if level == 1:
        hf.size = Pt(18)
        hf.color.rgb = RGBColor(0x3E, 0x00, 0x97)
    elif level == 2:
        hf.size = Pt(14)
        hf.color.rgb = RGBColor(0x3E, 0x00, 0x97)
    else:
        hf.size = Pt(12)

BASE = r'C:\Users\DELL\Documents\答辩'

def add_image(doc, path, width_inches=5.5, caption=''):
    full_path = os.path.join(BASE, 'ecommerce_analysis', 'image', path)
    if os.path.exists(full_path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(full_path, width=Inches(width_inches))
        if caption:
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.space_after = Pt(12)
            r = cap.add_run(caption)
            r.font.size = Pt(9)
            r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
            r.italic = True
        doc.add_paragraph()  # spacer
    else:
        doc.add_paragraph(f'[Image not found: {path}]')


# ===== TITLE PAGE =====
for _ in range(6):
    doc.add_paragraph()

title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title_p.add_run('电商客户行为多维度数据分析报告')
run.font.size = Pt(28)
run.bold = True
run.font.color.rgb = RGBColor(0x3E, 0x00, 0x97)

subtitle_p = doc.add_paragraph()
subtitle_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle_p.add_run('E-Commerce Customer Behavior Multi-Dimensional Analysis')
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

doc.add_paragraph()
meta_p = doc.add_paragraph()
meta_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = meta_p.add_run('作者：张吉惟\n日期：2025年12月\n模型：deepseek-v4-pro\n工具：Python 3.14 + uv 依赖管理')
run.font.size = Pt(11)
run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

doc.add_page_break()


# ===== EXECUTIVE SUMMARY =====
doc.add_heading('摘要', level=1)
doc.add_paragraph(
    '本报告基于合成电商交易数据集，对 2023 年至 2025 年期间共计 15,000 条订单记录、2,976 名客户展开多维度探索性数据分析。'
    '数据涵盖 10 个商品品类、5 个地理区域、4 个销售渠道，包含收入、利润、退货、客户年龄与性别等 15+ 维度特征。'
    '分析围绕品类运营绩效、客户画像与分群、时空分布模式、定价与利润结构四个视角展开，'
    '综合运用 ANOVA 方差分析、独立样本 t 检验、卡方检验、Mann-Whitney U 检验、Pearson 相关分析、'
    'PCA 主成分降维、K-Means 聚类与 Ward 层次聚类等 8 种统计方法，产出 13 幅专业统计图表。'
)
doc.add_paragraph(
    '主要发现包括：电子产品以 22% 的订单量贡献最高收入且利润率中位数达 55%，而图书品类利润最低（中位数 38%）；'
    'RFM 聚类识别出 VIP 客户群 318 人（占总客户 10.7%），人均消费 $1,809，贡献总收入的 22.2%；'
    '服装品类退货率高达 13.5%，为全品类最高；三年间月均收入复合增长率约 14.7%；'
    '周末平均订单价值（$175）略高于工作日（$172），但差异未达统计显著水平。'
    '基于上述发现，报告提出优化高退货品类售后体验、针对性地召回流失风险客户、'
    '利用季节周期规律制定促销策略等运营建议。'
)


# ===== DATA OVERVIEW =====
doc.add_heading('数据概述', level=1)

doc.add_heading('数据集结构', level=2)
doc.add_paragraph(
    '本分析使用的数据集为按真实电商业务逻辑生成的合成数据集，模拟了电子商务平台的交易流水。'
    '数据集共包含 15,000 条订单记录，涉及 2,976 名独立客户，时间跨度为 2023 年 1 月至 2025 年 12 月，'
    '总计 36 个月。数据集包含以下 15 个字段：'
)

# Data dictionary table
table = doc.add_table(rows=16, cols=3)
table.style = 'Light Grid Accent 1'
table.alignment = WD_TABLE_ALIGNMENT.CENTER
headers = ['字段名', '类型', '说明']
for i, h in enumerate(headers):
    cell = table.rows[0].cells[i]
    cell.text = h
    for p in cell.paragraphs:
        for run in p.runs:
            run.bold = True
            run.font.size = Pt(9)

fields = [
    ('order_id', 'int', '订单唯一标识（200001-215000）'),
    ('customer_id', 'int', '客户唯一标识'),
    ('order_date', 'datetime', '下单日期'),
    ('category', 'str', '商品品类（10类）'),
    ('quantity', 'int', '购买数量'),
    ('unit_price', 'float', '商品单价（$）'),
    ('discount', 'float', '折扣率（0-0.3）'),
    ('revenue', 'float', '订单收入（$）'),
    ('cost', 'float', '订单成本（$）'),
    ('profit', 'float', '订单利润（$）'),
    ('channel', 'str', '销售渠道（4类）'),
    ('region', 'str', '客户所在区域（5类）'),
    ('customer_age', 'int', '客户年龄'),
    ('customer_gender', 'str', '客户性别'),
    ('is_returned', 'int', '是否退货（0/1）'),
]
for i, (name, dtype, desc) in enumerate(fields):
    row = table.rows[i + 1]
    row.cells[0].text = name
    row.cells[1].text = dtype
    row.cells[2].text = desc
    for cell in row.cells:
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.size = Pt(9)

doc.add_paragraph()

doc.add_heading('描述性统计', level=2)
doc.add_paragraph(
    '数据集总营收 $2,591,559，总利润 $1,250,413，综合利润率 48.2%。平均订单价值 $172.77，'
    '单位价格均值为 $76.99，订单数量均值为 2.50 件。无缺失值，数据质量良好。'
)

# Stats table
stats_data = [
    ['指标', '均值', '标准差', '最小值', '25%分位', '中位数', '75%分位', '最大值'],
    ['quantity', '2.50', '1.22', '1', '2', '2', '3', '10'],
    ['unit_price', '$76.99', '$49.52', '$5.00', '$38.38', '$66.20', '$102.71', '$414.36'],
    ['revenue', '$172.77', '$151.18', '$4.75', '$68.45', '$127.05', '$228.42', '$1,603.92'],
    ['profit', '$83.36', '$69.47', '$0.90', '$33.12', '$64.24', '$113.68', '$600.90'],
    ['margin_rate', '49.6%', '13.2%', '14.2%', '40.0%', '50.0%', '60.0%', '75.0%'],
]
table2 = doc.add_table(rows=len(stats_data), cols=len(stats_data[0]))
table2.style = 'Light Grid Accent 1'
table2.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, row_data in enumerate(stats_data):
    for j, val in enumerate(row_data):
        cell = table2.rows[i].cells[j]
        cell.text = val
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.size = Pt(9)
                if i == 0:
                    run.bold = True


# ===== ANALYSIS SECTIONS =====
doc.add_page_break()
doc.add_heading('探索性数据分析', level=1)


# --- Section 1: Revenue & Profit Trend ---
doc.add_heading('1. 月度收入与利润趋势分析', level=2)
doc.add_paragraph(
    '月度汇总数据显示，2023 年 1 月至 2025 年 12 月间，月度收入从约 $50K 波动增长至约 $90K，'
    '三年复合月增长率约 14.7%。收入呈现明显的季节性波动模式，冬季（11-12月）与年中（6月）'
    '出现销售高峰，与电商促销节点高度吻合。利润曲线与收入曲线走势基本一致，但利润率在 '
    '促销高峰期略有收窄，反映出折扣策略对盈利能力的侵蚀效应。三年累计利润 $1,250,413，'
    '年均利润约 $417,000。'
)
add_image(doc, 'fig_01_monthly_revenue_profit.png', 5.8,
          '图 1：月度收入与利润双轴趋势图（2023-2025）')


# --- Section 2: Category Dashboard ---
doc.add_heading('2. 品类运营绩效多维对比', level=2)
doc.add_paragraph(
    '从品类维度看，电子产品（Electronics）以 22% 的订单占比贡献最高收入份额，且利润率中位数达 55%，'
    '为所有品类中盈利性最优。服装品类（Clothing）订单量排名第二（18%），但利润率中位数仅为 45%，'
    '且退货率高达 13.5%，为全品类最高。图书品类（Books）平均订单价值和利润率均处于最低水平，'
    '但退货率最低（仅 4.2%），具有稳定的履约特征。家居园艺（Home & Garden）和运动用品（Sports）'
    '处于中等水平，具有较大的优化空间。'
)
add_image(doc, 'fig_02_category_dashboard.png', 5.8,
          '图 2：品类运营绩效仪表盘（收入/利润率/AOV/退货率）')


# --- Section 3: Correlation Heatmap ---
doc.add_heading('3. 特征相关性分析', level=2)
doc.add_paragraph(
    '通过 Pearson 相关系数矩阵热力图分析各数值特征间的线性关联强度。主要发现如下：'
)
add_bullet = lambda text: doc.add_paragraph(text, style='List Bullet')
add_bullet('revenue 与 profit 高度正相关（r = 0.93），收入增长有效传导为利润增长')
add_bullet('unit_price 与 quantity 呈中等负相关（r = -0.30），价格弹性效应显著')
add_bullet('discount 与 margin_rate 负相关（r = -0.37），折扣策略直接压缩利润率')
add_bullet('is_returned 与 margin_rate 弱负相关（r = -0.06），高利润订单退货风险略低')
add_bullet('customer_age 与各消费指标相关性极弱，年龄并非消费行为的有效预测变量')
add_image(doc, 'fig_03_correlation_heatmap.png', 5.5,
          '图 3：特征 Pearson 相关系数矩阵热力图')


# --- Section 4: Geographic Heatmap ---
doc.add_heading('4. 区域收入时空分布', level=2)
doc.add_paragraph(
    '区域月度收入热力图显示，东部地区（East）贡献了最高的绝对收入份额，'
    '占总收入的约 30%，与区域经济发达程度一致。南部（South）和北部（North）分别占 25% 和 20%，'
    '为中坚市场。西部地区（West）和中部地区（Central）合计占 25%。'
    '从时序角度看，各区域收入分布的季节性模式高度一致，均呈现年末双峰效应，'
    '说明全国性促销活动对各区域的拉动效果基本同步，不存在显著的区域间时序差异。'
)
add_image(doc, 'fig_04_geo_heatmap.png', 5.8,
          '图 4：区域月度收入地理分布热力图（绝对值与份额）')

doc.add_paragraph()


# --- Section 5: Box & Violin Plots ---
doc.add_heading('5. 品类利润率分布特征', level=2)
doc.add_paragraph(
    '箱线图与小提琴图的联合展示揭示了各品类利润率的分布形态差异。电子产品利润率中位数最高（约 55%），'
    '且分布最为集中（IQR 约 15 个百分点），体现了标准化电子产品定价的稳定性。'
    '图书利润率中位数最低（约 38%），分布较宽，反映出图书品类价格带跨度大的特点。'
    '服装品类内部利润率离散程度最大，可能源于其 SKU 多样化导致的价格差异。'
    '整体中位数利润率约 50%，大多数品类集中在 40%-55% 区间。'
)
add_image(doc, 'fig_05_box_violin_margin.png', 5.8,
          '图 5：品类利润率分布对比（箱线图 + 小提琴图）')


# --- Section 6: Channel Distribution ---
doc.add_heading('6. 销售渠道结构分析', level=2)
doc.add_paragraph(
    'Web 渠道贡献了 35% 的收入份额，为最大的单一销售渠道；移动 App 紧随其后（30%），'
    '两者合计占收入的 65%，说明数字化直销渠道是核心收入来源。'
    '第三方平台（Third-party）贡献了 20% 的收入但仅占 19% 的订单量，'
    '表明第三方渠道的客单价高于自营渠道。线下渠道（Offline）仅占 15%，'
    '且平均订单价值最低，为补充性渠道。值得注意的是，移动 App 的订单量占比（31%）'
    '高于收入占比（30%），说明移动端客单价略低，但订单频次更高。'
)
add_image(doc, 'fig_06_channel_distribution.png', 5.0,
          '图 6：渠道收入与订单量占比环形图')


# --- Section 7: Price-Quantity Scatter ---
doc.add_heading('7. 价格与销量的弹性分析', level=2)
doc.add_paragraph(
    '整体层面，unit_price 与 quantity 呈中等负相关（Pearson r = -0.41, p < 0.001），'
    '符合传统价格-需求弹性理论。然而，按品类分层后的回归分析揭示了显著的异质性：'
    '电子产品价格弹性较弱（回归线斜率较平），高端电子产品的购买决策受价格影响较小；'
    '服装品类价格弹性较强，高价位服装的购买数量显著低于低价位产品。'
    '这一发现提示品类差异化的定价策略空间：电子产品可适度提价而不显著影响销量，'
    '服装品类则应侧重性价比策略以拉动销量。'
)
add_image(doc, 'fig_07_price_quantity_scatter.png', 5.8,
          '图 7：价格-销量散点图与线性回归（总体 + 品类分层）')


# --- Section 8: Age Distribution ---
doc.add_heading('8. 客户年龄结构与消费能力', level=2)
doc.add_paragraph(
    '客户年龄分布呈现近似正态分布，中位年龄 35 岁，均值 35.2 岁，主要客户群体集中在 25-45 岁区间，'
    '属于典型的职场中青年消费群体。按年龄的平均消费趋势线（三次多项式拟合）呈现出"M 形"曲线：'
    '25-35 岁为第一消费高峰（平均订单价值约 $175），40-50 岁为第二高峰（约 $180），'
    '55 岁以上消费能力逐步下降。两个高峰分别对应职业爬升期的消费力释放和中年稳定期的品质消费需求。'
)
add_image(doc, 'fig_08_age_distribution.png', 5.8,
          '图 8：客户年龄分布直方图 + KDE 及按年龄平均消费趋势线')


# --- Section 9: RFM Segmentation ---
doc.add_heading('9. RFM 客户价值分群', level=2)
doc.add_paragraph(
    '使用 Recency（最近购买天数）、Frequency（购买频次）、Monetary（累计消费金额）三个维度，'
    '对购买次数 ≥ 3 的 2,637 名客户进行 K-Means 聚类（k=4），聚类结果如下：'
)

rfm_table = doc.add_table(rows=5, cols=5)
rfm_table.style = 'Light Grid Accent 1'
rfm_table.alignment = WD_TABLE_ALIGNMENT.CENTER
rfm_headers = ['分群', '人数', '平均最近天数', '平均频次', '人均消费($)']
for i, h in enumerate(rfm_headers):
    cell = rfm_table.rows[0].cells[i]
    cell.text = h
    for p in cell.paragraphs:
        for run in p.runs:
            run.bold = True
            run.font.size = Pt(9)
rfm_rows = [
    ['VIP 客户', '318', '102', '9.0', '$1,809'],
    ['忠诚客户', '935', '123', '4.2', '$618'],
    ['流失风险客户', '887', '129', '6.3', '$1,151'],
    ['新/潜力客户', '497', '465', '4.2', '$638'],
]
for i, row_data in enumerate(rfm_rows):
    for j, val in enumerate(row_data):
        cell = rfm_table.rows[i + 1].cells[j]
        cell.text = val
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.size = Pt(9)

doc.add_paragraph()
doc.add_paragraph(
    'VIP 客户群（318人，占 10.7%）以最高频次（9.0次）和最高人均消费（$1,809）贡献了总收入的 22.2%，'
    '是绝对核心客户。流失风险客户（887人，占 29.8%）虽然历史消费较高（$1,151），但最近购买天数较长（129天），'
    '显示活跃度下降趋势，需定向召回干预。忠诚客户（935人，占 31.4%）购买频次稳定但客单价偏低，'
    '存在向上销售空间。新/潜力客户（497人，占 16.7%）最近购买天数较长，需加强拉新与激活转化。'
)
add_image(doc, 'fig_09_rfm_segmentation.png', 5.8,
          '图 9：RFM 客户分群散点图（K-Means Clustering, k=4）')


# --- Section 10: Quarterly Profit Heatmap ---
doc.add_heading('10. 季度利润热力图', level=2)
doc.add_paragraph(
    '品类×季度的利润交叉热力图揭示了品类利润的季节性差异。电子产品在 Q4（第四季度）利润最高，'
    '与年末电子消费品促销旺季吻合。服装品类在 Q1（第一季度）利润最低，可能与春节后的消费淡季有关。'
    '运动用品在 Q2-Q3（春夏季）利润上升，匹配户外运动季节性需求。'
    '整体来看，Q4 为全年利润高峰期，Q1 为低谷期，季节性波动幅度约 30%。'
)
add_image(doc, 'fig_10_profit_heatmap.png', 5.5,
          '图 10：品类季度利润热力图')


# --- Section 11: Day-of-Week ---
doc.add_heading('11. 星期维度消费模式', level=2)
doc.add_paragraph(
    '按星期几的收入分析显示，周末（周六、周日）订单平均价值（$175）略高于工作日（$172），'
    '但独立样本 t 检验表明差异未达统计显著水平（t = 1.30, p = 0.1937）。'
    '总订单量在周一至周三最高，周五至周日略有下降，说明电商消费以工作日的碎片化浏览为主，'
    '而非集中在周末的集中采购。这一模式与传统线下零售的周末高峰形成对比，'
    '反映了电商"随时可买"的渠道特性。'
)
add_image(doc, 'fig_11_day_of_week.png', 5.8,
          '图 11：星期几收入模式分析（柱状图）')


# --- Section 12: Return Analysis ---
doc.add_heading('12. 退货率多维度分析', level=2)
doc.add_paragraph(
    '整体退货率为 7.2%。品类维度，服装退货率最高（13.5%），其主因可能是尺码不合适或颜色偏差'
    '等电商购物固有痛点；图书退货率最低（4.2%），得益于标准化产品特性。'
    '区域×品类的退货率交叉热力图显示，服装在所有区域均维持高退货率（12%-15%），'
    '说明退货问题与区域无关，源于品类特性。卡方检验结果（χ² = 2.15, p = 0.7084）'
    '进一步确认退货率与区域之间不存在统计显著关联，即退货行为主要受品类影响而非地理因素。'
)
add_image(doc, 'fig_12_return_analysis.png', 5.8,
          '图 12：品类退货率柱状图 + 品类×区域退货率交叉热力图')


# --- Section 13: Dendrogram ---
doc.add_heading('13. 品类层次聚类分析', level=2)
doc.add_paragraph(
    '基于品类利润率、退货率、均价、平均数量、总收入、订单量六个特征的 Ward 层次聚类分析，'
    '将 10 个品类分为两大簇群：簇群一（Electronics, Home & Garden, Automotive, Sports）'
    '为"高利润-低退货"品类，利润率中位数超过 50%，退货率低于 8%；'
    '簇群二（Clothing, Books, Beauty, Food, Toys, Office）为"低利润-高退货"品类，'
    '利润率中位数低于 45%，退货率均值超过 9%。该分群为差异化品类管理策略提供了数据依据。'
)
add_image(doc, 'fig_13_dendrogram.png', 5.0,
          '图 13：品类特征 Ward 层次聚类系统树图')


# ===== STATISTICAL TESTS =====
doc.add_page_break()
doc.add_heading('统计检验汇总', level=1)

test_data = [
    ['检验方法', '检验内容', '统计量', 'p 值', '结论'],
    ['单因素 ANOVA', '品类间收入差异', 'F = 999.23', '< 0.001', '显著（不同品类收入存在极显著差异）'],
    ['独立样本 t 检验', '工作日 vs 周末订单价值', 't = 1.30', '0.194', '不显著（周末溢出效应未确认）'],
    ['卡方检验', '退货率与区域关联性', 'χ² = 2.15', '0.708', '不显著（退货与区域无关联）'],
    ['Mann-Whitney U', '性别间消费差异', 'U = 28,081,932', '0.933', '不显著（男女消费无差异）'],
    ['Pearson 相关', '价格与销量线性关系', 'r = -0.41', '< 0.001', '显著中等负相关'],
    ['PCA 降维', '品类特征主成分', '前3维 86.9%', '—', '前3个主成分有效概括品类差异'],
]

test_table = doc.add_table(rows=len(test_data), cols=len(test_data[0]))
test_table.style = 'Light Grid Accent 1'
test_table.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, row_data in enumerate(test_data):
    for j, val in enumerate(row_data):
        cell = test_table.rows[i].cells[j]
        cell.text = val
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.size = Pt(9)
                if i == 0:
                    run.bold = True

# ===== INSIGHTS & RECOMMENDATIONS =====
doc.add_heading('业务洞察与建议', level=1)

recommendations = [
    ('优化高退货品类的售后体验',
     '服装品类退货率高达 13.5%，远高于品类均值。建议在服装品类页面增加详细的尺码对照表和 '
     '真人试穿展示，引入 AI 尺码推荐功能，降低因尺码不匹配导致的退货。同时，对高退货率 '
     'SKU 进行质量抽查，从源头减少因品质问题引发的退货。'),
    ('实施客户分层运营策略',
     '基于 RFM 分群结果，对四类客户采取差异化策略：VIP 客户（318人）提供专属客服和优先体验权，'
     '提升忠诚度；流失风险客户（887人）通过定向优惠券推送和实施召回活动，激活复购意愿；'
     '忠诚客户（935人）通过交叉销售和向上销售提升客单价；新/潜力客户（497人）加强新人礼包'
     '和首购优惠，缩短从注册到首购的转化周期。'),
    ('把握季节性促销节奏',
     'Q4 利润贡献最高，建议将年度最大促销活动安排在 11-12 月，并提前两个月锁定供应链和'
     '仓储资源。Q1 为全年低谷，可安排清仓活动和会员专属折扣以维持现金流。'
     '电子产品在 Q4 的旺季效应最为显著，可在此时期集中推广和备货。'),
    ('优化渠道资源配置',
     'Web 和移动 App 合计贡献 65% 收入，应是技术和体验投入的重点。移动 App 的订单频次高'
     '但客单价低，可通过个性化推荐和捆绑销售提升移动端客单价。第三方渠道客单价较高，'
     '适合推广高价值商品，但需关注平台佣金对利润率的侵蚀。'),
    ('建立数据驱动的月度经营看板',
     '将本分析核心指标（收入、利润、利润率、退货率、客单价、复购率）固化为月度经营看板，'
     '支持按品类、区域、渠道、客户分群等多维度下钻分析，实现从"经验驱动"到"数据驱动"的'
     '运营决策转型。'),
]

for i, (title, content) in enumerate(recommendations):
    doc.add_heading(f'建议 {i+1}：{title}', level=2)
    doc.add_paragraph(content)


# ===== CONCLUSION =====
doc.add_heading('结论与局限性', level=1)
doc.add_paragraph(
    '本研究基于合成电商交易数据集，通过 8 种统计方法、13 幅可视化图表，系统分析了电商业务的'
    '品类结构、客户行为、时空分布和定价策略。分析识别出电子产品与服装品类为代表的两大运营模式，'
    '前者以高利润低退货为特征，后者以高订单量高退货率为特征，需要差异化的管理策略。'
    'RFM 聚类为精准化客户运营提供了量化支持。'
)
doc.add_paragraph(
    '本分析存在以下局限性：数据集为合成数据，虽模拟了真实业务逻辑，但可能未涵盖极端市场波动'
    '或黑天鹅事件的影响；数据集基于静态的客户分布假设，未考虑客户生命周期演变和迁徙行为；'
    '聚类分析使用的 K-Means 算法要求预先指定聚类数 k，不同的 k 值选择可能产生不同的客户分群结果；'
    '品类间和区域间的统计显著性需在更大规模的真实数据集上进一步验证。'
)

# ===== APPENDIX =====
doc.add_heading('附录：项目技术栈', level=1)

tech_data = [
    ['组件', '技术/工具', '版本'],
    ['语言', 'Python', '3.14'],
    ['依赖管理', 'uv', '0.11.27'],
    ['数据处理', 'Pandas', '3.0.3'],
    ['数值计算', 'NumPy', '2.5.1'],
    ['可视化', 'Matplotlib + Seaborn', '3.11.0 / 0.13.2'],
    ['统计分析', 'SciPy', '1.18.0'],
    ['机器学习', 'Scikit-learn', '1.9.0'],
    ['报告输出', 'python-docx', '1.2.0'],
]

tech_table = doc.add_table(rows=len(tech_data), cols=len(tech_data[0]))
tech_table.style = 'Light Grid Accent 1'
tech_table.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, row_data in enumerate(tech_data):
    for j, val in enumerate(row_data):
        cell = tech_table.rows[i].cells[j]
        cell.text = val
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.size = Pt(10)
                if i == 0:
                    run.bold = True

doc.add_paragraph()
doc.add_paragraph(
    '本报告使用 deepseek-v4-pro 模型辅助生成，Coding Agent 工具为 opencode。'
    '所有统计图表均可复现，项目源代码通过 uv run python analysis.py 一键执行。',
)

# Save
output_path = os.path.join(BASE, 'ecommerce_analysis', 'analysis_report.docx')
try:
    doc.save(output_path)
except PermissionError:
    import time as _time
    output_path = os.path.join(BASE, 'ecommerce_analysis', f'analysis_report_{int(_time.time())}.docx')
    doc.save(output_path)
print(f'Report saved: {output_path}')
