import pandas as pd
from sqlalchemy import text
from database import get_db_connection
from logger import logger

def extract_table(table_name: str) -> pd.DataFrame:
    """
    Extracts all rows from a specific database table and returns a Pandas DataFrame.
    """
    logger.info(f"Extracting raw data from table: {table_name}...")
    try:
        with get_db_connection() as conn:
            query = text(f"SELECT * FROM {table_name}")
            df = pd.read_sql_query(query, conn)
            
        logger.info(f"Successfully extracted {len(df)} rows from {table_name}.")
        return df
    except Exception as e:
        logger.error(f"Failed to extract table {table_name}: {e}")
        raise

def extract_all_data() -> dict:
    """
    Extracts all tables required for the ETL pipeline and returns them in a dictionary of DataFrames.
    """
    tables = ['customers', 'products', 'orders', 'sales']
    extracted_data = {}
    
    for table in tables:
        extracted_data[table] = extract_table(table)
        
    return extracted_data
