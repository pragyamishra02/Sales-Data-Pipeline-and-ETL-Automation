import os
import logging

def setup_logger(name="automation_pipeline", log_file="logs/automation_pipeline.log", level=logging.INFO):
    """
    Sets up a logger that outputs to both console and a log file.
    
    Args:
        name (str): Name of the logger.
        log_file (str): Absolute or relative path to the log file.
        level (int): Logging level (e.g. logging.INFO).
        
    Returns:
        logging.Logger: Configured logger instance.
    """
    # Ensure logs directory exists
    log_dir = os.path.dirname(log_file)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
        
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Avoid duplicate handlers if logger is already configured
    if logger.handlers:
        return logger
        
    # Standard format for logs
    formatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] [%(filename)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 1. Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 2. File Handler
    try:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Warning: Could not create file logger at {log_file} due to: {e}. Logging to console only.")
        
    return logger

# Create and export default logger
logger = setup_logger()
