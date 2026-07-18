import time
import schedule
from logger import logger

def start_pipeline_scheduler():
    """
    Starts the scheduler loop, registering the pipeline to run daily at 9:00 AM.
    """
    logger.info("Initializing schedule configurations...")
    
    # Import locally to prevent circular dependencies
    from main import run_pipeline
    
    # Register task: Daily at 9:00 AM
    schedule.every().day.at("09:00").do(run_pipeline)
    
    logger.info("=========================================")
    logger.info("SCHEDULER RUNNING: Daily execution set at 09:00 AM.")
    logger.info("Press Ctrl+C to stop the scheduler.")
    logger.info("=========================================")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Scheduler background service stopped manually by user.")
    except Exception as e:
        logger.error(f"Scheduler service crashed: {e}", exc_info=True)
        raise
