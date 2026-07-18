import os
from contextlib import contextmanager
from sqlalchemy import create_engine, text
from config import config
from logger import logger

# Global state
engine = None
db_dialect = "mysql"  # Can be 'mysql' or 'sqlite'

def initialize_engine():
    """
    Attempts to initialize the SQLAlchemy engine.
    First tries MySQL, and falls back to SQLite if connection fails.
    """
    global engine, db_dialect
    
    # 1. Attempt MySQL connection
    try:
        logger.info(f"Attempting to connect to MySQL database on {config.DB_HOST}:{config.DB_PORT}...")
        mysql_engine = create_engine(
            config.db_url,
            pool_size=5,
            max_overflow=10,
            pool_recycle=3600,
            pool_pre_ping=True,
            connect_args={"connect_timeout": 3}  # Fail fast if server down
        )
        
        # Test connection
        with mysql_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            
        engine = mysql_engine
        db_dialect = "mysql"
        logger.info("Successfully connected to MySQL database. Primary dialect set to MySQL.")
        return True
        
    except Exception as mysql_err:
        logger.warning(
            f"MySQL connection failed: {mysql_err}. "
            "Falling back to local SQLite database for analytics pipeline execution."
        )
        
        # 2. Setup SQLite fallback
        try:
            sqlite_db_path = os.path.join(config.REPORTS_DIR, "sales_reporting.db")
            # SQLite connection string requires 3 slashes for relative path, 4 for absolute path on Windows
            # Standardize path slashes for SQLAlchemy
            sqlite_db_path_clean = sqlite_db_path.replace("\\", "/")
            sqlite_engine = create_engine(f"sqlite:///{sqlite_db_path_clean}")
            
            # Test connection
            with sqlite_engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                
            engine = sqlite_engine
            db_dialect = "sqlite"
            logger.info(f"SQLite fallback engine initialized successfully at: {sqlite_db_path}")
            return True
        except Exception as sqlite_err:
            logger.critical(f"Failed to initialize SQLite fallback engine: {sqlite_err}")
            engine = None
            raise ConnectionError("No database could be initialized (both MySQL and SQLite failed).") from sqlite_err

# Initialize engine on module import
initialize_engine()

@contextmanager
def get_db_connection():
    """
    Context manager to safely borrow and return a connection from the pool.
    """
    global engine
    if engine is None:
        # Re-try initialization once
        initialize_engine()
        if engine is None:
            raise ConnectionError("Database engine is not initialized. Check configuration and database status.")
    
    conn = engine.connect()
    try:
        yield conn
    except Exception as e:
        logger.error(f"Database transaction error: {e}")
        raise
    finally:
        conn.close()

def execute_sql_file(file_path: str, connect_to_db: bool = True) -> bool:
    """
    Parses and executes a raw SQL script (MySQL specific).
    Only used when db_dialect == 'mysql'.
    """
    if db_dialect != "mysql":
        logger.warning("Skipping SQL script execution. SQL script execution is only supported for MySQL dialect.")
        return False
        
    if not os.path.exists(file_path):
        logger.error(f"SQL file not found at: {file_path}")
        return False
        
    db_url = config.db_url if connect_to_db else config.db_url_no_db
    temp_engine = create_engine(db_url)
    
    try:
        with temp_engine.connect() as conn:
            with open(file_path, 'r', encoding='utf-8') as f:
                sql_content = f.read()
                
            # Basic query splitter
            queries = []
            current_query = []
            for line in sql_content.splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith('--') or stripped.startswith('#') or stripped.startswith('/*'):
                    continue
                current_query.append(line)
                if stripped.endswith(';'):
                    queries.append("\n".join(current_query))
                    current_query = []
            
            with conn.begin():
                for query in queries:
                    if query.strip():
                        conn.execute(text(query))
            logger.info(f"Successfully executed SQL file: {file_path}")
            return True
    except Exception as e:
        logger.error(f"Error executing SQL file {file_path}: {e}")
        return False
    finally:
        temp_engine.dispose()

def seed_sqlite_database() -> bool:
    """
    Programmatically seeds the SQLite database using Pandas to_sql.
    """
    logger.info("Starting SQLite database seeding...")
    try:
        from scripts.generate_mock_data import get_mock_data_dataframes
        dfs = get_mock_data_dataframes()
        
        # Write tables
        with get_db_connection() as conn:
            for table_name, df in dfs.items():
                logger.info(f"Seeding SQLite table '{table_name}' with {len(df)} rows...")
                # SQLite doesn't need schema pre-creation when using Pandas to_sql
                df.to_sql(name=table_name, con=conn, if_exists="replace", index=False)
                
        logger.info("SQLite database seeding completed successfully.")
        return True
    except Exception as e:
        logger.error(f"Failed to seed SQLite database: {e}")
        return False

def initialize_and_seed_db() -> bool:
    """
    Orchestrates schema creation and seeding.
    For MySQL: runs SQL script files.
    For SQLite: writes Pandas DataFrames directly.
    """
    global db_dialect
    
    if db_dialect == "mysql":
        logger.info("Seeding MySQL Database via SQL script files...")
        # 1. Create database and table schemas
        create_schema_path = os.path.join(config.WORKSPACE_DIR, "sql", "create_database.sql")
        success_schema = execute_sql_file(create_schema_path, connect_to_db=False)
        if not success_schema:
            logger.error("Failed to initialize database schema in MySQL.")
            return False
            
        # 2. Insert records
        insert_data_path = os.path.join(config.WORKSPACE_DIR, "sql", "insert_data.sql")
        success_seed = execute_sql_file(insert_data_path, connect_to_db=True)
        if not success_seed:
            logger.error("Failed to seed database records in MySQL.")
            return False
            
        logger.info("MySQL database initialized and seeded successfully.")
        return True
    else:
        logger.info("Seeding local SQLite fallback database...")
        return seed_sqlite_database()
