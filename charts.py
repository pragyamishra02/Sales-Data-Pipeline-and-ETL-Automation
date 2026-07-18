import os
import matplotlib.pyplot as plt
import pandas as pd
from config import config
from logger import logger

# Set global Matplotlib configurations for a professional, clean corporate style
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']
plt.rcParams['axes.edgecolor'] = '#E2E8F0'
plt.rcParams['axes.linewidth'] = 0.8
plt.rcParams['xtick.color'] = '#4A5568'
plt.rcParams['ytick.color'] = '#4A5568'
plt.rcParams['text.color'] = '#1A202C'
plt.rcParams['axes.labelcolor'] = '#1A202C'

# Corporate Color Palette
COLORS = {
    'primary': '#1B365D',      # Classic Navy
    'secondary': '#5C768D',    # Slate Blue
    'accent': '#00A896',       # Deep Teal
    'accent_light': '#83C5BE', # Soft Sage
    'background': '#F8FAFC',   # Soft Off-white
    'grid': '#F1F5F9',         # Very light grey
    'text': '#1E293B',
    'muted': '#64748B'
}

def generate_monthly_trend_chart(monthly_trend_df: pd.DataFrame, output_dir: str) -> str:
    """Generates a line chart for Monthly Revenue and Profit Trend."""
    logger.info("Generating Monthly Revenue and Profit Trend chart...")
    
    # Prepare labels (e.g. "2023 Jan" or "Jan '23")
    df = monthly_trend_df.copy()
    df['MonthYear'] = df['Month'].str[:3] + " '" + df['Year'].astype(str).str[-2:]
    
    fig, ax1 = plt.subplots(figsize=(10, 5), dpi=100)
    fig.patch.set_facecolor('#FFFFFF')
    ax1.set_facecolor('#FFFFFF')
    
    # Plot Revenue (Line)
    line1 = ax1.plot(df['MonthYear'], df['Revenue'], color=COLORS['primary'], marker='o', linewidth=2.5, label='Revenue')
    ax1.fill_between(df['MonthYear'], df['Revenue'], color=COLORS['primary'], alpha=0.08)
    
    # Plot Profit (Bar or Line, let's do a line in teal)
    line2 = ax1.plot(df['MonthYear'], df['Profit'], color=COLORS['accent'], marker='s', linewidth=2, linestyle='--', label='Profit')
    
    # Customizing axes
    ax1.set_title("Monthly Revenue & Profit Trend", fontsize=14, fontweight='bold', pad=15, color=COLORS['primary'])
    ax1.set_ylabel("Amount ($)", fontsize=11, fontweight='semibold')
    ax1.grid(color=COLORS['grid'], linestyle='-', linewidth=0.8)
    
    # Clean up X axis labels (skip some if there are too many)
    x_ticks = df['MonthYear']
    if len(x_ticks) > 15:
        # Show every 2nd or 3rd tick to avoid overlap
        plt.xticks(range(0, len(x_ticks), 2), x_ticks[::2], rotation=45, ha='right')
    else:
        plt.xticks(rotation=45, ha='right')
        
    # Format Y axis as currency
    import matplotlib.ticker as ticker
    formatter = ticker.FuncFormatter(lambda x, pos: f"${x:,.0f}")
    ax1.yaxis.set_major_formatter(formatter)
    
    # Legend
    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc='upper left', frameon=True, facecolor='#FFFFFF', edgecolor='#E2E8F0')
    
    plt.tight_layout()
    chart_path = os.path.join(output_dir, "monthly_trend.png")
    plt.savefig(chart_path, dpi=120, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    
    return chart_path

def generate_top_products_chart(top_products_df: pd.DataFrame, output_dir: str) -> str:
    """Generates a horizontal bar chart of Top 10 Products by Revenue."""
    logger.info("Generating Top 10 Products by Revenue chart...")
    
    # Reverse so the highest is at the top of the horizontal bar chart
    df = top_products_df.copy().head(10).iloc[::-1]
    
    fig, ax = plt.subplots(figsize=(10, 5), dpi=100)
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')
    
    # Shorten long product names for visibility
    short_names = [name[:30] + '...' if len(name) > 30 else name for name in df['product_name']]
    
    # Plot bar
    bars = ax.barh(short_names, df['Revenue'], color=COLORS['secondary'], height=0.6)
    
    # Style bars
    for bar in bars:
        width = bar.get_width()
        ax.text(width + (df['Revenue'].max() * 0.01), bar.get_y() + bar.get_height()/2, 
                f"${width:,.0f}", 
                va='center', ha='left', fontsize=9, fontweight='semibold', color=COLORS['primary'])
                
    ax.set_title("Top 10 Products by Revenue", fontsize=14, fontweight='bold', pad=15, color=COLORS['primary'])
    ax.set_xlabel("Revenue ($)", fontsize=11, fontweight='semibold')
    ax.grid(axis='x', color=COLORS['grid'], linestyle='-', linewidth=0.8)
    
    # Format X axis
    import matplotlib.ticker as ticker
    formatter = ticker.FuncFormatter(lambda x, pos: f"${x:,.0f}")
    ax.xaxis.set_major_formatter(formatter)
    
    # Hide top and right spines
    for spine in ['top', 'right']:
        ax.spines[spine].set_visible(False)
        
    plt.tight_layout()
    chart_path = os.path.join(output_dir, "top_products.png")
    plt.savefig(chart_path, dpi=120, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    
    return chart_path

def generate_regional_sales_chart(regional_sales_df: pd.DataFrame, output_dir: str) -> str:
    """Generates a donut chart of Regional Revenue Distribution."""
    logger.info("Generating Regional Revenue Distribution chart...")
    
    df = regional_sales_df.copy()
    total_rev = df['Revenue'].sum()
    
    # Group small states into "Other"
    df['Share'] = df['Revenue'] / total_rev
    top_n = df.head(5)
    others_rev = df['Revenue'].iloc[5:].sum()
    
    if others_rev > 0:
        others_row = pd.DataFrame([{'state': 'Other States', 'Revenue': others_rev, 'Share': others_rev / total_rev}])
        plot_df = pd.concat([top_n, others_row], ignore_index=True)
    else:
        plot_df = top_n
        
    fig, ax = plt.subplots(figsize=(7, 5), dpi=100)
    fig.patch.set_facecolor('#FFFFFF')
    
    # Theme colors for donut slices
    colors = [COLORS['primary'], COLORS['secondary'], COLORS['accent'], COLORS['accent_light'], '#A0AEC0', '#CBD5E1']
    
    wedges, texts, autotexts = ax.pie(
        plot_df['Revenue'], 
        labels=plot_df['state'], 
        autopct='%1.1f%%',
        startangle=90, 
        colors=colors[:len(plot_df)],
        wedgeprops=dict(width=0.4, edgecolor='w', linewidth=1.5),
        pctdistance=0.75
    )
    
    # Clean up pie labels style
    for text in texts:
        text.set_color(COLORS['text'])
        text.set_fontsize(10)
    for autotext in autotexts:
        autotext.set_color('#FFFFFF')
        autotext.set_fontsize(9)
        autotext.set_weight('bold')
        
    ax.set_title("Revenue Share by State", fontsize=14, fontweight='bold', pad=15, color=COLORS['primary'])
    
    plt.tight_layout()
    chart_path = os.path.join(output_dir, "regional_sales.png")
    plt.savefig(chart_path, dpi=120, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    
    return chart_path

def generate_category_performance_chart(category_perf_df: pd.DataFrame, output_dir: str) -> str:
    """Generates a grouped bar chart of Revenue vs Profit by Category."""
    logger.info("Generating Product Category Performance chart...")
    
    # Group by category only to keep it clean
    df = category_perf_df.groupby('category').agg({
        'Revenue': 'sum',
        'Profit': 'sum'
    }).reset_index().sort_values(by='Revenue', ascending=False)
    
    fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
    fig.patch.set_facecolor('#FFFFFF')
    ax.set_facecolor('#FFFFFF')
    
    import numpy as np
    x = np.arange(len(df['category']))
    width = 0.35
    
    # Plot bars
    bar1 = ax.bar(x - width/2, df['Revenue'], width, label='Revenue', color=COLORS['primary'])
    bar2 = ax.bar(x + width/2, df['Profit'], width, label='Profit', color=COLORS['accent'])
    
    # Style chart
    ax.set_title("Performance by Product Category", fontsize=14, fontweight='bold', pad=15, color=COLORS['primary'])
    ax.set_ylabel("Amount ($)", fontsize=11, fontweight='semibold')
    ax.set_xticks(x)
    ax.set_xticklabels(df['category'], fontsize=10, fontweight='semibold')
    ax.legend(loc='upper right', frameon=True, facecolor='#FFFFFF', edgecolor='#E2E8F0')
    ax.grid(axis='y', color=COLORS['grid'], linestyle='-', linewidth=0.8)
    
    # Format Y axis
    import matplotlib.ticker as ticker
    formatter = ticker.FuncFormatter(lambda val, pos: f"${val:,.0f}")
    ax.yaxis.set_major_formatter(formatter)
    
    # Hide top/right borders
    for spine in ['top', 'right']:
        ax.spines[spine].set_visible(False)
        
    plt.tight_layout()
    chart_path = os.path.join(output_dir, "category_performance.png")
    plt.savefig(chart_path, dpi=120, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    
    return chart_path

def generate_all_charts(analysis_results: dict) -> dict:
    """
    Orchestrates the generation of all analytical charts.
    """
    logger.info("Starting chart generation pipeline...")
    os.makedirs(config.TEMP_DIR, exist_ok=True)
    
    # Ensure matplotlib doesn't complain about GUI threads in headless environments
    plt.switch_backend('Agg')
    
    paths = {}
    try:
        paths['monthly_trend'] = generate_monthly_trend_chart(analysis_results['monthly_trend'], config.TEMP_DIR)
        paths['top_products'] = generate_top_products_chart(analysis_results['top_10_products'], config.TEMP_DIR)
        paths['regional_sales'] = generate_regional_sales_chart(analysis_results['regional_sales'], config.TEMP_DIR)
        paths['category_perf'] = generate_category_performance_chart(analysis_results['category_perf'], config.TEMP_DIR)
        logger.info("All charts generated successfully.")
    except Exception as e:
        logger.error(f"Error in chart generation pipeline: {e}")
        raise
        
    return paths
