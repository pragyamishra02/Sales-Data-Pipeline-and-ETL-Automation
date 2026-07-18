import os
from dotenv import load_dotenv

# Load env variables from the workspace .env
load_dotenv()

class Config:
    # 1. Database Configurations
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
    DB_NAME = os.getenv("DB_NAME", "sales_reporting")
    
    # SQLAlchemy Connection string format
    @property
    def db_url(self) -> str:
        # URL encode password or use it directly (if no special characters, simple string formatting is okay)
        import urllib.parse
        encoded_password = urllib.parse.quote_plus(self.DB_PASSWORD)
        return f"mysql+pymysql://{self.DB_USER}:{encoded_password}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        
    @property
    def db_url_no_db(self) -> str:
        """Returns connection string without target database (useful for database creation scripts)"""
        import urllib.parse
        encoded_password = urllib.parse.quote_plus(self.DB_PASSWORD)
        return f"mysql+pymysql://{self.DB_USER}:{encoded_password}@{self.DB_HOST}:{self.DB_PORT}/"

    # 2. Email Server Configurations
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    
    # Comma separated list of recipients
    _raw_recipients = os.getenv("EMAIL_RECIPIENTS", "")
    EMAIL_RECIPIENTS = [email.strip() for email in _raw_recipients.split(",") if email.strip()]
    
    # Email mock mode (saves email body & files to disk instead of sending via SMTP)
    EMAIL_MOCK = os.getenv("EMAIL_MOCK", "True").lower() in ("true", "1", "yes")

    # 3. Output Directory Paths
    WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))
    REPORTS_DIR = os.path.join(WORKSPACE_DIR, "reports")
    LOGS_DIR = os.path.join(WORKSPACE_DIR, "logs")
    SCREENSHOTS_DIR = os.path.join(WORKSPACE_DIR, "screenshots")
    TEMP_DIR = os.path.join(WORKSPACE_DIR, "reports", "temp_charts")

    @classmethod
    def ensure_directories(cls):
        """Creates the necessary directories for reports, logs, and screenshots if they don't exist."""
        for directory in [cls.REPORTS_DIR, cls.LOGS_DIR, cls.SCREENSHOTS_DIR, cls.TEMP_DIR]:
            os.makedirs(directory, exist_ok=True)

# Run directories creation automatically on import
Config.ensure_directories()
config = Config()
