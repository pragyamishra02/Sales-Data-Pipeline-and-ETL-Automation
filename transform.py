import pandas as pd
import numpy as np
from logger import logger

def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans and standardizes the customers DataFrame."""
    logger.info("Cleaning customers raw data...")
    df = df.copy()
    
    # Remove duplicate customer_id or records
    df = df.drop_duplicates(subset=['customer_id'])
    
    # Handle missing values
    df['email'] = df['email'].fillna('unknown@example.com')
    df['phone'] = df['phone'].fillna('N/A')
    df['postal_code'] = df['postal_code'].fillna('00000')
    df['city'] = df['city'].fillna('Unknown City')
    df['state'] = df['state'].fillna('Unknown State')
    
    # Standardize text columns
    df['first_name'] = df['first_name'].astype(str).str.strip().str.capitalize()
    df['last_name'] = df['last_name'].astype(str).str.strip().str.capitalize()
    df['email'] = df['email'].astype(str).str.strip().str.lower()
    df['city'] = df['city'].astype(str).str.strip().str.title()
    df['state'] = df['state'].astype(str).str.strip().str.title()
    df['segment'] = df['segment'].astype(str).str.strip().str.title()
    
    # Type conversion
    df['customer_id'] = df['customer_id'].astype(int)
    
    logger.info(f"Cleaned customers dataset. Active records: {len(df)}")
    return df

def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans and standardizes the products DataFrame."""
    logger.info("Cleaning products raw data...")
    df = df.copy()
    
    # Deduplicate
    df = df.drop_duplicates(subset=['product_id'])
    
    # Standardize text
    df['product_name'] = df['product_name'].astype(str).str.strip()
    df['category'] = df['category'].astype(str).str.strip().str.title()
    df['sub_category'] = df['sub_category'].astype(str).str.strip().str.title()
    
    # Convert and validate numeric ranges
    df['product_id'] = df['product_id'].astype(int)
    df['unit_price'] = pd.to_numeric(df['unit_price'], errors='coerce').fillna(0.0)
    df['unit_cost'] = pd.to_numeric(df['unit_cost'], errors='coerce').fillna(0.0)
    
    # Eliminate rows with negative prices/costs
    df = df[(df['unit_price'] >= 0) & (df['unit_cost'] >= 0)]
    
    logger.info(f"Cleaned products dataset. Active records: {len(df)}")
    return df

def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans and standardizes the orders DataFrame."""
    logger.info("Cleaning orders raw data...")
    df = df.copy()
    
    # Deduplicate
    df = df.drop_duplicates(subset=['order_id'])
    
    # Type casting and date parsing
    df['order_id'] = df['order_id'].astype(int)
    df['customer_id'] = df['customer_id'].astype(int)
    
    df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
    df['ship_date'] = pd.to_datetime(df['ship_date'], errors='coerce')
    
    # Drop rows with invalid order_date
    df = df.dropna(subset=['order_date'])
    # Fallback ship_date if null or before order_date
    df['ship_date'] = df['ship_date'].fillna(df['order_date'])
    invalid_ship_dates = df['ship_date'] < df['order_date']
    df.loc[invalid_ship_dates, 'ship_date'] = df.loc[invalid_ship_dates, 'order_date']
    
    # Standardize text
    df['ship_mode'] = df['ship_mode'].astype(str).str.strip().str.title()
    
    logger.info(f"Cleaned orders dataset. Active records: {len(df)}")
    return df

def clean_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans and standardizes the sales DataFrame."""
    logger.info("Cleaning sales transactions raw data...")
    df = df.copy()
    
    # Deduplicate
    df = df.drop_duplicates(subset=['sales_id'])
    
    # Validate formats
    df['sales_id'] = df['sales_id'].astype(int)
    df['order_id'] = df['order_id'].astype(int)
    df['product_id'] = df['product_id'].astype(int)
    
    df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce').fillna(1).astype(int)
    df['unit_price'] = pd.to_numeric(df['unit_price'], errors='coerce').fillna(0.0)
    df['unit_cost'] = pd.to_numeric(df['unit_cost'], errors='coerce').fillna(0.0)
    df['discount'] = pd.to_numeric(df['discount'], errors='coerce').fillna(0.0)
    
    # Filter out rows with negative/zero quantities and negative pricing/discounts
    df = df[df['quantity'] > 0]
    df = df[df['unit_price'] >= 0]
    df = df[df['unit_cost'] >= 0]
    # Discount constraint (0.0 to 1.0)
    df = df[(df['discount'] >= 0.0) & (df['discount'] <= 1.0)]
    
    logger.info(f"Cleaned sales dataset. Active records: {len(df)}")
    return df

def transform_and_enrich_data(extracted_data: dict) -> dict:
    """
    Cleans all extracted DataFrames and merges them to create a combined transactions dataset.
    Generates all calculated business fields.
    """
    # 1. Clean individual DataFrames
    cust_df = clean_customers(extracted_data['customers'])
    prod_df = clean_products(extracted_data['products'])
    ord_df = clean_orders(extracted_data['orders'])
    sales_df = clean_sales(extracted_data['sales'])
    
    logger.info("Enriching and joining sales transaction records...")
    
    # 2. Merge DataFrames
    # Merge Sales with Orders
    enriched_df = pd.merge(sales_df, ord_df, on='order_id', how='inner')
    
    # Merge with Products to get category hierarchy (use suffix to avoid duplicate price/cost fields)
    enriched_df = pd.merge(enriched_df, prod_df[['product_id', 'product_name', 'category', 'sub_category']], on='product_id', how='inner')
    
    # Merge with Customers to get customer info
    enriched_df = pd.merge(enriched_df, cust_df[['customer_id', 'first_name', 'last_name', 'email', 'city', 'state', 'segment']], on='customer_id', how='inner')
    
    # 3. Calculated Columns
    # Revenue = quantity * unit_price * (1 - discount)
    enriched_df['Revenue'] = enriched_df['quantity'] * enriched_df['unit_price'] * (1 - enriched_df['discount'])
    enriched_df['Revenue'] = enriched_df['Revenue'].round(2)
    
    # Cost = quantity * unit_cost
    enriched_df['Cost'] = enriched_df['quantity'] * enriched_df['unit_cost']
    enriched_df['Cost'] = enriched_df['Cost'].round(2)
    
    # Profit = Revenue - Cost
    enriched_df['Profit'] = enriched_df['Revenue'] - enriched_df['Cost']
    enriched_df['Profit'] = enriched_df['Profit'].round(2)
    
    # Date Parts
    enriched_df['Year'] = enriched_df['order_date'].dt.year
    enriched_df['Quarter'] = 'Q' + enriched_df['order_date'].dt.quarter.astype(str)
    enriched_df['Month'] = enriched_df['order_date'].dt.strftime('%B')
    enriched_df['MonthNum'] = enriched_df['order_date'].dt.month # For sorting
    
    # Full Name for reporting convenience
    enriched_df['CustomerName'] = enriched_df['first_name'] + " " + enriched_df['last_name']
    
    logger.info(f"ETL Transformation complete. Total enriched records: {len(enriched_df)}")
    
    return {
        'customers': cust_df,
        'products': prod_df,
        'orders': ord_df,
        'sales': sales_df,
        'enriched_sales': enriched_df
    }
