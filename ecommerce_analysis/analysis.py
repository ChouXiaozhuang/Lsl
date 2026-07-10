import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.font_manager as fm
import seaborn as sns
from scipy import stats
from scipy.cluster.hierarchy import dendrogram, linkage
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

sns.set_theme(style='whitegrid', font_scale=1.1)
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150


# ============================================================
# 1. Generate Synthetic E-Commerce Dataset
# ============================================================
np.random.seed(42)
n_orders = 15000
n_customers = 3000

categories = ['Electronics', 'Clothing', 'Home & Garden', 'Sports', 'Books',
              'Beauty', 'Food', 'Toys', 'Office', 'Automotive']
regions = ['East', 'South', 'North', 'West', 'Central']
channels = ['Web', 'Mobile App', 'Third-party', 'Offline']

customer_ids = np.random.choice(range(10001, 10001 + n_customers), n_orders)
customer_ages = {cid: int(np.clip(np.random.normal(35, 12), 18, 75))
                 for cid in set(customer_ids)}
customer_region = {cid: np.random.choice(regions, p=[0.30, 0.25, 0.20, 0.15, 0.10])
                   for cid in set(customer_ids)}
customer_gender = {cid: np.random.choice(['F', 'M'], p=[0.52, 0.48])
                   for cid in set(customer_ids)}

cat_weights = [0.22, 0.18, 0.14, 0.12, 0.10, 0.08, 0.07, 0.05, 0.03, 0.01]
cat_base_price = [120, 55, 80, 65, 25, 40, 20, 30, 50, 200]
cat_cost_ratio = [0.55, 0.35, 0.40, 0.45, 0.60, 0.25, 0.50, 0.38, 0.42, 0.58]

start_date = datetime(2023, 1, 1)
end_date = datetime(2025, 12, 31)
days_range = (end_date - start_date).days

date_seasonal = [1.0 + 0.3 * np.sin(2 * np.pi * i / 365) for i in range(days_range + 1)]
date_trend = np.linspace(0.9, 1.4, days_range + 1)

records = []
for i in range(n_orders):
    cid = customer_ids[i]
    cat_idx = np.random.choice(len(categories), p=cat_weights)
    category = categories[cat_idx]

    day_offset = np.random.randint(0, days_range)
    s = date_seasonal[day_offset]
    t = date_trend[day_offset]
    base = cat_base_price[cat_idx]
    price = max(5, np.random.normal(base * t * s, base * 0.25))
    quantity = max(1, int(np.random.poisson(1.5) + 1))
    discount = np.random.choice([0, 0, 0, 0.05, 0.1, 0.15, 0.2, 0.3])
    revenue = price * quantity * (1 - discount)
    cost = price * quantity * cat_cost_ratio[cat_idx]
    profit = revenue - cost

    returns_flag = 0
    if np.random.random() < 0.06 + (0.08 if category == 'Clothing' else 0):
        returns_flag = 1

    records.append({
        'order_id': 200001 + i,
        'customer_id': cid,
        'order_date': start_date + timedelta(days=day_offset),
        'category': category,
        'quantity': quantity,
        'unit_price': round(price, 2),
        'discount': discount,
        'revenue': round(revenue, 2),
        'cost': round(cost, 2),
        'profit': round(profit, 2),
        'channel': np.random.choice(channels, p=[0.35, 0.30, 0.20, 0.15]),
        'region': customer_region[cid],
        'customer_age': customer_ages[cid],
        'customer_gender': customer_gender[cid],
        'is_returned': returns_flag,
    })

df = pd.DataFrame(records)
df['order_date'] = pd.to_datetime(df['order_date'])
df['month'] = df['order_date'].dt.to_period('M')
df['year'] = df['order_date'].dt.year
df['quarter'] = df['order_date'].dt.quarter
df['day_of_week'] = df['order_date'].dt.dayofweek
df['margin_rate'] = df['profit'] / df['revenue']
df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)

print(f'Dataset: {len(df)} orders, {df["customer_id"].nunique()} customers')
print(f'Date range: {df["order_date"].min().date()} ~ {df["order_date"].max().date()}')
print(f'Total revenue: ${df["revenue"].sum():,.0f}, Total profit: ${df["profit"].sum():,.0f}')
print(f'Overall margin: {df["profit"].sum()/df["revenue"].sum()*100:.1f}%')

# ============================================================
# 2. Data Quality Check & Descriptive Statistics
# ============================================================
print('\n===== Descriptive Statistics =====')
desc_cols = ['quantity', 'unit_price', 'revenue', 'cost', 'profit', 'margin_rate']
print(df[desc_cols].describe().to_string())

nulls = df.isnull().sum()
print(f'\nMissing values: {nulls[nulls > 0].to_dict() if nulls.any() else "None"}')

# ============================================================
# 3. Visualizations
# ============================================================

# --- Fig 1: Monthly Revenue & Profit Trend (Time Series) ---
monthly = df.groupby('month').agg(
    revenue=('revenue', 'sum'),
    profit=('profit', 'sum'),
    orders=('order_id', 'count'),
    avg_order_value=('revenue', 'mean')
).reset_index()
monthly['month_label'] = monthly['month'].astype(str)
monthly['profit_margin'] = monthly['profit'] / monthly['revenue'] * 100

fig, ax1 = plt.subplots(figsize=(16, 7))
months = range(len(monthly))
ax1.fill_between(months, monthly['revenue'].values / 1000, alpha=0.35, color='#4472C4',
                 label='Revenue (K$)')
ax1.plot(months, monthly['revenue'].values / 1000, color='#4472C4', linewidth=2.0)
ax1.set_ylabel('Revenue / Profit (K$)', fontsize=13, color='#4472C4')
ax1.tick_params(axis='y', labelcolor='#4472C4')
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:,.0f}'))

ax2 = ax1.twinx()
ax2.fill_between(months, monthly['profit'].values / 1000, alpha=0.25, color='#2E8B57',
                 label='Profit (K$)')
ax2.plot(months, monthly['profit'].values / 1000, color='#2E8B57', linewidth=2.0)
ax2.set_ylabel('Profit (K$)', fontsize=13, color='#2E8B57')
ax2.tick_params(axis='y', labelcolor='#2E8B57')
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:,.0f}'))

ticks = range(0, len(monthly), 3)
ax1.set_xticks(ticks)
ax1.set_xticklabels([monthly['month_label'].iloc[t] for t in ticks], rotation=45, ha='right')

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=10)
ax1.set_title('Monthly Revenue & Profit Trend (2023-2025)', fontsize=16, fontweight='bold')
fig.tight_layout()
fig.savefig('image/fig_01_monthly_revenue_profit.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_01')

# --- Fig 2: Category Performance Comparison (Grouped Bar) ---
cat_stats = df.groupby('category').agg(
    revenue=('revenue', 'sum'),
    profit=('profit', 'sum'),
    orders=('order_id', 'count'),
    avg_price=('unit_price', 'mean'),
    margin=('margin_rate', 'mean'),
    return_rate=('is_returned', 'mean')
).sort_values('revenue', ascending=False)

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# Subplot 1: Revenue by category
ax = axes[0, 0]
colors_bar = ['#4472C4' if p > 0 else '#C00000' for p in cat_stats['profit']]
bars = ax.barh(cat_stats.index[::-1], cat_stats['revenue'].values[::-1] / 1000,
               color=colors_bar[::-1], height=0.7)
ax.set_title('Revenue by Category (K$)', fontsize=13, fontweight='bold')
ax.set_xlabel('Revenue (K$)')
for bar, val in zip(bars, cat_stats['revenue'].values[::-1] / 1000):
    ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
            f'{val:,.0f}', va='center', fontsize=9)

# Subplot 2: Profit margin by category
ax = axes[0, 1]
cats_sorted = cat_stats.sort_values('margin')
bars = ax.barh(cats_sorted.index, cats_sorted['margin'] * 100,
               color=['#2E8B57' if v > 0.3 else '#ED7D31' for v in cats_sorted['margin']],
               height=0.7)
ax.set_title('Profit Margin by Category (%)', fontsize=13, fontweight='bold')
ax.set_xlabel('Margin Rate (%)')
ax.axvline(x=df['profit'].sum() / df['revenue'].sum() * 100, color='red',
           linestyle='--', linewidth=1.5, label='Average')
ax.legend(fontsize=9)

# Subplot 3: Average order value
ax = axes[1, 0]
avg_val = df.groupby('category')['revenue'].mean().sort_values()
bars = ax.barh(avg_val.index, avg_val.values, color='#A23B72', height=0.7)
ax.set_title('Average Order Value by Category ($)', fontsize=13, fontweight='bold')
ax.set_xlabel('AOV ($)')

# Subplot 4: Return rate
ax = axes[1, 1]
ret_rate = cat_stats['return_rate'].sort_values() * 100
bars = ax.barh(ret_rate.index, ret_rate.values, color='#F18F01', height=0.7)
ax.set_title('Return Rate by Category (%)', fontsize=13, fontweight='bold')
ax.set_xlabel('Return Rate (%)')

fig.suptitle('Category-Level Performance Dashboard', fontsize=16, fontweight='bold', y=1.01)
fig.tight_layout()
fig.savefig('image/fig_02_category_dashboard.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_02')

# --- Fig 3: Correlation Heatmap ---
corr_cols = ['quantity', 'unit_price', 'discount', 'revenue', 'profit',
             'margin_rate', 'is_returned', 'is_weekend', 'customer_age']
corr_df = df[corr_cols].copy()
corr_matrix = corr_df.corr()

mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
fig, ax = plt.subplots(figsize=(12, 10))
sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.2f', cmap='RdBu_r',
            center=0, vmin=-1, vmax=1, linewidths=0.8, square=True,
            cbar_kws={'shrink': 0.8, 'label': 'Pearson Correlation'},
            ax=ax)
ax.set_title('Feature Correlation Heatmap', fontsize=16, fontweight='bold')
fig.tight_layout()
fig.savefig('image/fig_03_correlation_heatmap.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_03')

# --- Fig 4: Regional Sales Heatmap (Pivot Table) ---
df['year_month'] = df['order_date'].dt.to_period('M').astype(str)
region_monthly = df.pivot_table(values='revenue', index='region', columns='year_month',
                                aggfunc='sum')
region_monthly.columns = region_monthly.columns.astype(str)
region_monthly = region_monthly.fillna(0)
region_monthly_norm = region_monthly.div(region_monthly.sum(axis=1), axis=0)

fig, axes = plt.subplots(1, 2, figsize=(18, 7))

# Absolute revenue heatmap
sns.heatmap(region_monthly / 1000, annot=True, fmt='.0f', cmap='YlOrRd',
            linewidths=0.5, ax=axes[0], cbar_kws={'label': 'Revenue (K$)'})
axes[0].set_title('Regional Monthly Revenue (K$)', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Month')
axes[0].set_ylabel('Region')
axes[0].tick_params(axis='x', rotation=45)

# Normalized heatmap
sns.heatmap(region_monthly_norm * 100, annot=True, fmt='.1f', cmap='Blues',
            linewidths=0.5, ax=axes[1], cbar_kws={'label': 'Revenue Share (%)'})
axes[1].set_title('Regional Revenue Share (%)', fontsize=14, fontweight='bold')
axes[1].set_xlabel('Month')
axes[1].set_ylabel('Region')
axes[1].tick_params(axis='x', rotation=45)

fig.suptitle('Geographic Revenue Distribution Heatmap', fontsize=16, fontweight='bold')
fig.tight_layout()
fig.savefig('image/fig_04_geo_heatmap.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_04')

# --- Fig 5: Box Plot & Violin Plot (Margin by Category) ---
fig, axes = plt.subplots(1, 2, figsize=(18, 7))

cats_by_median = df.groupby('category')['margin_rate'].median().sort_values().index.tolist()
sns.boxplot(data=df, y='category', x='margin_rate', order=cats_by_median,
            palette='Set2', width=0.6, showfliers=False, ax=axes[0])
axes[0].axvline(x=df['margin_rate'].median(), color='red', linestyle='--',
                linewidth=1.5, alpha=0.7, label=f'Median: {df["margin_rate"].median():.2%}')
axes[0].set_title('Profit Margin Distribution by Category (Box Plot)', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Margin Rate')
axes[0].legend(fontsize=9)

sns.violinplot(data=df, y='category', x='margin_rate', order=cats_by_median,
               palette='Set2', inner='quartile', ax=axes[1])
axes[1].axvline(x=df['margin_rate'].median(), color='red', linestyle='--',
                linewidth=1.5, alpha=0.7, label=f'Median: {df["margin_rate"].median():.2%}')
axes[1].set_title('Profit Margin Distribution by Category (Violin Plot)', fontsize=14, fontweight='bold')
axes[1].set_xlabel('Margin Rate')
axes[1].legend(fontsize=9)

fig.tight_layout()
fig.savefig('image/fig_05_box_violin_margin.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_05')

# --- Fig 6: Sales Channel Distribution (Pie + Donut) ---
channel_revenue = df.groupby('channel')['revenue'].sum().sort_values(ascending=False)
channel_orders = df.groupby('channel')['order_id'].count().sort_values(ascending=False)

fig, axes = plt.subplots(1, 2, figsize=(14, 7))
colors_pie = ['#4472C4', '#ED7D31', '#A5A5A5', '#FFC000']

wedges1, texts1, autotexts1 = axes[0].pie(
    channel_revenue.values, labels=None, autopct='%1.1f%%',
    colors=colors_pie, startangle=90, pctdistance=0.8,
    wedgeprops=dict(width=0.6, edgecolor='white'))
for t in autotexts1:
    t.set_fontsize(10)
    t.set_fontweight('bold')
axes[0].set_title('Revenue Share by Channel', fontsize=14, fontweight='bold')
axes[0].legend(wedges1, [f'{ch}\n(${rev/1000:,.0f}K)' for ch, rev in
                         zip(channel_revenue.index, channel_revenue.values)],
               loc='center left', bbox_to_anchor=(-0.3, 0.5), fontsize=10)

wedges2, texts2, autotexts2 = axes[1].pie(
    channel_orders.values, labels=None, autopct='%1.1f%%',
    colors=colors_pie, startangle=90, pctdistance=0.8,
    wedgeprops=dict(width=0.6, edgecolor='white'))
for t in autotexts2:
    t.set_fontsize(10)
    t.set_fontweight('bold')
axes[1].set_title('Order Volume Share by Channel', fontsize=14, fontweight='bold')
axes[1].legend(wedges2, [f'{ch}\n({cnt:,} orders)' for ch, cnt in
                         zip(channel_orders.index, channel_orders.values)],
               loc='center left', bbox_to_anchor=(-0.3, 0.5), fontsize=10)

fig.tight_layout()
fig.savefig('image/fig_06_channel_distribution.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_06')

# --- Fig 7: Scatter Plot with Regression (Price vs. Quantity) ---
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# Overall
ax = axes[0]
sns.regplot(data=df.sample(3000), x='unit_price', y='quantity',
            scatter_kws={'alpha': 0.3, 's': 15, 'color': '#4472C4'},
            line_kws={'color': '#C00000', 'linewidth': 2},
            ax=ax)
ax.set_title('Price vs. Quantity Scatter with Regression', fontsize=14, fontweight='bold')
ax.set_xlabel('Unit Price ($)')
ax.set_ylabel('Quantity')
slope, intercept, r_value, p_value, std_err = stats.linregress(
    df['unit_price'], df['quantity'])
ax.text(0.05, 0.95, f'r = {r_value:.3f}\np = {p_value:.2e}', transform=ax.transAxes,
        fontsize=11, verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

# By category (selected)
ax = axes[1]
top_cats = df['category'].value_counts().head(4).index.tolist()
for i, cat in enumerate(top_cats):
    sub = df[df['category'] == cat]
    sns.regplot(data=sub.sample(min(800, len(sub))), x='unit_price', y='quantity',
                scatter_kws={'alpha': 0.3, 's': 12},
                line_kws={'linewidth': 2},
                label=cat, ax=ax, truncate=True)
ax.set_title('Price vs. Quantity by Category', fontsize=14, fontweight='bold')
ax.set_xlabel('Unit Price ($)')
ax.set_ylabel('Quantity')
ax.legend(fontsize=10)

fig.tight_layout()
fig.savefig('image/fig_07_price_quantity_scatter.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_07')

# --- Fig 8: Customer Age Distribution & Revenue (Histogram + KDE) ---
age_revenue = df.groupby('customer_age').agg(
    avg_revenue=('revenue', 'mean'),
    count=('order_id', 'count')
).reset_index()

fig, axes = plt.subplots(2, 1, figsize=(14, 10))

ax = axes[0]
sns.histplot(df['customer_age'], bins=40, kde=True, color='#4472C4',
             edgecolor='white', alpha=0.7, ax=ax)
ax.axvline(x=df['customer_age'].median(), color='#C00000', linestyle='--',
           linewidth=2, label=f'Median Age: {df["customer_age"].median():.0f}')
ax.axvline(x=df['customer_age'].mean(), color='#ED7D31', linestyle='--',
           linewidth=2, label=f'Mean Age: {df["customer_age"].mean():.1f}')
ax.set_title('Customer Age Distribution with KDE', fontsize=14, fontweight='bold')
ax.set_xlabel('Age')
ax.set_ylabel('Count')
ax.legend(fontsize=10)

ax = axes[1]
ax.bar(age_revenue['customer_age'], age_revenue['avg_revenue'],
       color='#2E8B57', alpha=0.7, width=0.8)
z = np.polyfit(age_revenue['customer_age'], age_revenue['avg_revenue'], 3)
p = np.poly1d(z)
x_smooth = np.linspace(age_revenue['customer_age'].min(), age_revenue['customer_age'].max(), 200)
ax.plot(x_smooth, p(x_smooth), color='#C00000', linewidth=2.5, label='Polynomial Fit (degree=3)')
ax.set_title('Average Revenue by Customer Age with Trend Curve', fontsize=14, fontweight='bold')
ax.set_xlabel('Age')
ax.set_ylabel('Avg Revenue ($)')
ax.legend(fontsize=10)

fig.tight_layout()
fig.savefig('image/fig_08_age_distribution.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_08')

# --- Fig 9: RFM Customer Segmentation (Scatter + Cluster) ---
ref_date = df['order_date'].max() + timedelta(days=1)
rfm = df.groupby('customer_id').agg(
    Recency=('order_date', lambda x: (ref_date - x.max()).days),
    Frequency=('order_id', 'count'),
    Monetary=('revenue', 'sum')
).reset_index()
rfm = rfm[rfm['Frequency'] >= 3]

rfm_scaled = StandardScaler().fit_transform(rfm[['Recency', 'Frequency', 'Monetary']])
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
rfm['cluster'] = kmeans.fit_predict(rfm_scaled)

cluster_names = {
    0: 'VIP Customers', 1: 'Loyal Customers',
    2: 'At-Risk Customers', 3: 'New/Potential'
}
cluster_centers = pd.DataFrame(
    StandardScaler().fit(rfm[['Recency', 'Frequency', 'Monetary']]).inverse_transform(
        kmeans.cluster_centers_),
    columns=['Recency', 'Frequency', 'Monetary']
)
cluster_centers.index = [f'{i}: {cluster_names[i]}' for i in range(4)]

fig, axes = plt.subplots(1, 2, figsize=(18, 7))

ax = axes[0]
colors_cluster = ['#4472C4', '#ED7D31', '#A5A5A5', '#2E8B57']
for c in sorted(rfm['cluster'].unique()):
    sub = rfm[rfm['cluster'] == c]
    ax.scatter(sub['Recency'], sub['Monetary'], c=colors_cluster[c],
               label=f'Cluster {c}: {cluster_names[c]}', alpha=0.5, s=12, edgecolors='none')
ax.set_xlabel('Recency (days since last purchase)')
ax.set_ylabel('Monetary (total spend $)')
ax.set_title('Customer Segmentation: Recency vs Monetary', fontsize=14, fontweight='bold')
ax.legend(fontsize=9, markerscale=2)

ax = axes[1]
ax.scatter(rfm['Frequency'], rfm['Monetary'], c=[colors_cluster[c] for c in rfm['cluster']],
           alpha=0.5, s=12, edgecolors='none')
ax.set_xlabel('Frequency (orders)')
ax.set_ylabel('Monetary (total spend $)')
ax.set_title('Customer Segmentation: Frequency vs Monetary', fontsize=14, fontweight='bold')

sm = plt.cm.ScalarMappable(cmap=plt.cm.colors.ListedColormap(colors_cluster),
                            norm=plt.Normalize(0, 3))
cbar = fig.colorbar(sm, ax=axes.ravel().tolist(), ticks=[0, 1, 2, 3], shrink=0.6)
cbar.set_ticklabels([cluster_names[i] for i in range(4)])
cbar.set_label('Customer Segment', fontsize=11)

fig.suptitle('RFM Customer Segmentation (K-Means Clustering)', fontsize=16, fontweight='bold')
fig.tight_layout()
fig.savefig('image/fig_09_rfm_segmentation.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_09')

# --- Cluster Profile Stats ---
rfm_profile = rfm.groupby('cluster').agg(
    count=('customer_id', 'count'),
    avg_recency=('Recency', 'mean'),
    avg_frequency=('Frequency', 'mean'),
    avg_monetary=('Monetary', 'mean'),
    total_revenue=('Monetary', 'sum')
).round(1)
rfm_profile.index = [f'{i}: {cluster_names[i]}' for i in range(4)]
print('\n===== Customer Segmentation Profile =====')
print(rfm_profile.to_string())

# --- Fig 10: Quarterly Heatmap by Category ---
quarterly = df.pivot_table(values='profit', index='category', columns='quarter',
                           aggfunc='sum')
quarterly.columns = [f'Q{q}' for q in quarterly.columns]
quarterly = quarterly.fillna(0)

fig, ax = plt.subplots(figsize=(12, 8))
sns.heatmap(quarterly / 1000, annot=True, fmt='.0f', cmap='RdYlGn', center=0,
            linewidths=1, square=True, cbar_kws={'label': 'Profit (K$)'}, ax=ax)
ax.set_title('Quarterly Profit Heatmap by Category', fontsize=16, fontweight='bold')
fig.tight_layout()
fig.savefig('image/fig_10_profit_heatmap.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_10')

# --- Fig 11: Day-of-Week Sales Pattern ---
dow_revenue = df.groupby('day_of_week').agg(
    total_revenue=('revenue', 'sum'),
    avg_revenue=('revenue', 'mean'),
    orders=('order_id', 'count')
).reset_index()
day_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
dow_revenue['day_name'] = dow_revenue['day_of_week'].map(lambda x: day_names[x])
dow_revenue = dow_revenue.sort_values('day_of_week')

fig, axes = plt.subplots(1, 2, figsize=(16, 6))

ax = axes[0]
ax.bar(dow_revenue['day_name'], dow_revenue['total_revenue'] / 1000,
       color=['#A5A5A5' if i < 5 else '#ED7D31' for i in range(7)], width=0.6, edgecolor='white')
for i, row in dow_revenue.iterrows():
    ax.text(i, row['total_revenue'] / 1000 + 1, f'${row["total_revenue"]/1000:,.0f}K',
            ha='center', fontsize=10, fontweight='bold')
ax.set_title('Total Revenue by Day of Week', fontsize=14, fontweight='bold')
ax.set_xlabel('Day')
ax.set_ylabel('Revenue (K$)')

ax = axes[1]
ax.bar(dow_revenue['day_name'], dow_revenue['avg_revenue'],
       color=['#A5A5A5' if i < 5 else '#ED7D31' for i in range(7)], width=0.6, edgecolor='white')
overall_avg = df['revenue'].mean()
ax.axhline(y=overall_avg, color='#C00000', linestyle='--', linewidth=1.5,
           label=f'Overall Avg: ${overall_avg:.2f}')
for i, row in dow_revenue.iterrows():
    ax.text(i, row['avg_revenue'] + 0.5, f'${row["avg_revenue"]:.2f}',
            ha='center', fontsize=10, fontweight='bold')
ax.set_title('Average Order Value by Day of Week', fontsize=14, fontweight='bold')
ax.set_xlabel('Day')
ax.set_ylabel('Avg Order Value ($)')
ax.legend(fontsize=10)

fig.tight_layout()
fig.savefig('image/fig_11_day_of_week.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_11')

# --- Fig 12: Return Rate Analysis (Bar + Heatmap) ---
return_by_cat_region = df.pivot_table(values='is_returned', index='category',
                                       columns='region', aggfunc='mean') * 100

fig, axes = plt.subplots(1, 2, figsize=(18, 7))

ax = axes[0]
return_by_cat = df.groupby('category')['is_returned'].mean().sort_values() * 100
bars = ax.barh(return_by_cat.index, return_by_cat.values, color='#C00000', height=0.7,
               alpha=0.8)
overall_return = df['is_returned'].mean() * 100
ax.axvline(x=overall_return, color='blue', linestyle='--', linewidth=2,
           label=f'Overall: {overall_return:.1f}%')
ax.set_title('Return Rate by Category', fontsize=14, fontweight='bold')
ax.set_xlabel('Return Rate (%)')
ax.legend(fontsize=10)
for bar, val in zip(bars, return_by_cat.values):
    ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
            f'{val:.1f}%', va='center', fontsize=10)

ax = axes[1]
sns.heatmap(return_by_cat_region, annot=True, fmt='.1f', cmap='Reds',
            linewidths=0.8, cbar_kws={'label': 'Return Rate (%)'}, ax=ax)
ax.set_title('Return Rate Heatmap: Category x Region', fontsize=14, fontweight='bold')
ax.set_xlabel('Region')
ax.set_ylabel('Category')

fig.tight_layout()
fig.savefig('image/fig_12_return_analysis.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_12')

# --- Fig 13: Hierarchical Clustering Dendrogram ---
agg_features = df.groupby('category').agg(
    avg_margin=('margin_rate', 'mean'),
    return_rate=('is_returned', 'mean'),
    avg_price=('unit_price', 'mean'),
    avg_quantity=('quantity', 'mean'),
    total_revenue=('revenue', 'sum'),
    total_orders=('order_id', 'count')
)
agg_scaled = StandardScaler().fit_transform(agg_features)
linkage_matrix = linkage(agg_scaled, method='ward')

fig, ax = plt.subplots(figsize=(12, 7))
dendrogram(linkage_matrix, labels=agg_features.index.tolist(), leaf_font_size=11,
           color_threshold=0.7 * max(linkage_matrix[:, 2]), ax=ax)
ax.set_title('Category Hierarchical Clustering Dendrogram (Ward Method)',
             fontsize=15, fontweight='bold')
ax.set_ylabel('Euclidean Distance')
fig.tight_layout()
fig.savefig('image/fig_13_dendrogram.png', dpi=150, bbox_inches='tight')
plt.close(fig)
print('Saved fig_13')

# ============================================================
# 4. Statistical Tests
# ============================================================
print('\n===== Statistical Tests =====')

# ANOVA: Revenue across categories
cat_groups = [df[df['category'] == c]['revenue'].values for c in categories]
f_stat, p_anova = stats.f_oneway(*cat_groups)
print(f'ANOVA (revenue ~ category): F = {f_stat:.2f}, p = {p_anova:.2e}')

# T-test: Weekend vs Weekday revenue
weekday_rev = df[df['is_weekend'] == 0]['revenue']
weekend_rev = df[df['is_weekend'] == 1]['revenue']
t_stat, p_ttest = stats.ttest_ind(weekday_rev, weekend_rev)
print(f'T-test (weekend vs weekday revenue): t = {t_stat:.2f}, p = {p_ttest:.4f}')

# Chi-square: Return rate vs region
return_region_ct = pd.crosstab(df['region'], df['is_returned'])
chi2, p_chi2, dof, expected = stats.chi2_contingency(return_region_ct)
print(f'Chi-square (return ~ region): chi2 = {chi2:.2f}, p = {p_chi2:.4f}')

# Mann-Whitney: Revenue by gender
female_rev = df[df['customer_gender'] == 'F']['revenue']
male_rev = df[df['customer_gender'] == 'M']['revenue']
u_stat, p_mw = stats.mannwhitneyu(female_rev, male_rev, alternative='two-sided')
print(f'Mann-Whitney U (revenue ~ gender): U = {u_stat:.0f}, p = {p_mw:.4f}')

# PCA Variance Explained
pca = PCA(n_components=6)
pca.fit(agg_scaled)
print(f'PCA explained variance: {pca.explained_variance_ratio_.round(3).tolist()}')

print('\n===== Analysis Complete: 13 figures generated =====')
