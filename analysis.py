import pandas as pd
from logger import logger

def perform_business_analysis(enriched_df: pd.DataFrame) -> dict:
    """
    Performs all analytical calculations on the enriched sales DataFrame.
    
    Returns:
        dict: A dictionary containing various analytical DataFrames and KPI metrics.
    """
    logger.info("Performing analytical calculations on enriched business data...")
    
    analysis_results = {}
    
    # 1. Top-Level KPIs
    total_revenue = enriched_df['Revenue'].sum()
    total_cost = enriched_df['Cost'].sum()
    total_profit = enriched_df['Profit'].sum()
    profit_margin = (total_profit / total_revenue) if total_revenue > 0 else 0.0
    
    total_orders = enriched_df['order_id'].nunique()
    total_quantity = enriched_df['quantity'].sum()
    
    # Average Order Value (AOV) = Total Revenue / Total Orders
    aov = (total_revenue / total_orders) if total_orders > 0 else 0.0
    
    analysis_results['kpis'] = {
        'total_revenue': float(total_revenue),
        'total_cost': float(total_cost),
        'total_profit': float(total_profit),
        'profit_margin': float(profit_margin),
        'total_orders': int(total_orders),
        'total_quantity': int(total_quantity),
        'aov': float(aov)
    }
    
    # 2. Monthly Revenue and Profit Trend (sorted by Year and MonthNum)
    monthly_trend = enriched_df.groupby(['Year', 'MonthNum', 'Month']).agg(
        Revenue=('Revenue', 'sum'),
        Cost=('Cost', 'sum'),
        Profit=('Profit', 'sum'),
        OrderCount=('order_id', 'nunique'),
        UnitsSold=('quantity', 'sum')
    ).reset_index()
    monthly_trend = monthly_trend.sort_values(by=['Year', 'MonthNum']).drop(columns=['MonthNum'])
    analysis_results['monthly_trend'] = monthly_trend
    
    # 3. Product Category and Sub-category Performance
    category_perf = enriched_df.groupby(['category', 'sub_category']).agg(
        Revenue=('Revenue', 'sum'),
        Cost=('Cost', 'sum'),
        Profit=('Profit', 'sum'),
        UnitsSold=('quantity', 'sum')
    ).reset_index().sort_values(by='Revenue', ascending=False)
    # Add Margin column
    category_perf['ProfitMargin'] = (category_perf['Profit'] / category_perf['Revenue']).fillna(0.0)
    analysis_results['category_perf'] = category_perf
    
    # 4. Top 10 Products by Revenue
    top_products = enriched_df.groupby(['product_name', 'category']).agg(
        Revenue=('Revenue', 'sum'),
        Profit=('Profit', 'sum'),
        UnitsSold=('quantity', 'sum')
    ).reset_index().sort_values(by='Revenue', ascending=False)
    
    analysis_results['top_10_products'] = top_products.head(10)
    
    # 5. Best & Worst Selling Products (Best by Quantity, Worst by Quantity)
    # Best selling
    analysis_results['best_selling_products'] = top_products.sort_values(by='UnitsSold', ascending=False).head(10)
    # Worst selling (filter for products that actually sold, sorting ascending by units sold)
    analysis_results['worst_selling_products'] = top_products[top_products['UnitsSold'] > 0].sort_values(by='UnitsSold', ascending=True).head(10)
    
    # 6. Top 10 Customers by Revenue
    top_customers = enriched_df.groupby(['CustomerName', 'segment', 'city', 'state']).agg(
        Revenue=('Revenue', 'sum'),
        Profit=('Profit', 'sum'),
        OrderCount=('order_id', 'nunique'),
        UnitsSold=('quantity', 'sum')
    ).reset_index().sort_values(by='Revenue', ascending=False)
    
    analysis_results['top_10_customers'] = top_customers.head(10)
    
    # 7. Regional Sales Performance (by State)
    regional_sales = enriched_df.groupby(['state']).agg(
        Revenue=('Revenue', 'sum'),
        Profit=('Profit', 'sum'),
        OrderCount=('order_id', 'nunique'),
        UnitsSold=('quantity', 'sum')
    ).reset_index().sort_values(by='Revenue', ascending=False)
    regional_sales['ProfitMargin'] = (regional_sales['Profit'] / regional_sales['Revenue']).fillna(0.0)
    analysis_results['regional_sales'] = regional_sales
    
    # 8. Customer Segment Performance
    segment_perf = enriched_df.groupby(['segment']).agg(
        Revenue=('Revenue', 'sum'),
        Profit=('Profit', 'sum'),
        OrderCount=('order_id', 'nunique'),
        UnitsSold=('quantity', 'sum')
    ).reset_index().sort_values(by='Revenue', ascending=False)
    segment_perf['ProfitMargin'] = (segment_perf['Profit'] / segment_perf['Revenue']).fillna(0.0)
    analysis_results['segment_perf'] = segment_perf
    
    logger.info("Business analysis calculations completed.")
    return analysis_results
