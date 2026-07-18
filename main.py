#!/usr/bin/env python
"""
Main Automation Orchestrator CLI
Controls database seeding, pipeline execution, scheduling, and cleanup.
"""

import os
import shutil
import argparse
import sys
from datetime import datetime

from config import config
from logger import logger
import database
import extract
import transform
import analysis
import charts
import report
import email_sender

def cleanup_temp_files():
    """Cleans up temporary charts directory to save disk space."""
    if os.path.exists(config.TEMP_DIR):
        logger.info(f"Cleaning up temporary chart directory: {config.TEMP_DIR}")
        try:
            shutil.rmtree(config.TEMP_DIR)
            logger.info("Temporary files cleaned successfully.")
        except Exception as e:
            logger.warning(f"Failed to delete temp charts directory: {e}")

def run_pipeline() -> bool:
    """
    Orchestrates the execution of the entire ETL and reporting pipeline.
    
    Returns:
        bool: True if pipeline completed successfully, False otherwise.
    """
    logger.info("=========================================")
    logger.info("STARTING DATA ANALYTICS PIPELINE EXECUTION")
    logger.info("=========================================")
    start_time = datetime.now()
    
    try:
        # 1. Verify Database Connection
        logger.info(f"Database dialect in use: {database.db_dialect.upper()}")
        
        # 2. Extract Phase
        logger.info("--- PHASE 1: DATA EXTRACTION ---")
        raw_data = extract.extract_all_data()
        
        # 3. Transform Phase
        logger.info("--- PHASE 2: DATA CLEANING & TRANSFORMATION ---")
        transformed_data = transform.transform_and_enrich_data(raw_data)
        enriched_sales = transformed_data['enriched_sales']
        
        if len(enriched_sales) == 0:
            logger.error("No enriched sales records found after transformation. Pipeline aborted.")
            return False
            
        # 4. Analysis Phase
        logger.info("--- PHASE 3: BUSINESS ANALYTICS ---")
        analysis_results = analysis.perform_business_analysis(enriched_sales)
        
        # 5. Charts Visualization Phase
        logger.info("--- PHASE 4: VISUAL CHART GENERATION ---")
        chart_paths = charts.generate_all_charts(analysis_results)
        
        # 6. Report Generation Phase
        logger.info("--- PHASE 5: EXCEL REPORT CREATION ---")
        report_path = report.generate_excel_report(transformed_data, analysis_results, chart_paths)
        
        # 7. Email Delivery Phase
        logger.info("--- PHASE 6: EMAIL NOTIFICATION ---")
        email_sender.send_report_email(analysis_results['kpis'], analysis_results, report_path)
        
        # 8. Cleanup
        cleanup_temp_files()
        
        duration = datetime.now() - start_time
        logger.info("=========================================")
        logger.info(f"PIPELINE EXECUTED SUCCESSFULLY IN {duration.total_seconds():.2f}s")
        logger.info(f"Generated report: {report_path}")
        logger.info("=========================================")
        return True
        
    except Exception as e:
        logger.critical(f"Pipeline execution failed due to an unhandled error: {e}", exc_info=True)
        # Attempt temp file cleanup even on failure
        cleanup_temp_files()
        return False

def seed_database():
    """Handles schema creation and database seeding."""
    logger.info("=========================================")
    logger.info("STARTING DATABASE INITIALIZATION & SEEDING")
    logger.info("=========================================")
    
    # 1. Initialize engine
    database.initialize_engine()
    
    # 2. Seed
    success = database.initialize_and_seed_db()
    if success:
        logger.info("Database initialized and seeded successfully.")
    else:
        logger.error("Failed to seed database.")
        sys.exit(1)
        
    logger.info("=========================================")

def start_scheduler():
    """Starts the scheduler module to run the pipeline periodically."""
    import scheduler
    scheduler.start_pipeline_scheduler()

def main():
    parser = argparse.ArgumentParser(
        description="Automated SQL Data Reporting and Email System - CLI Orchestrator"
    )
    parser.add_index = False  # Avoid conflicts
    
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--seed", action="store_true", 
        help="Initialize database tables and seed mock data before running."
    )
    group.add_argument(
        "--run-now", action="store_true", 
        help="Run the ETL reporting pipeline immediately and exit."
    )
    group.add_argument(
        "--scheduler", action="store_true", 
        help="Enter background scheduler loop directly."
    )
    
    args = parser.parse_index_args = parser.parse_args()
    
    # Process commands
    if args.seed:
        seed_database()
        # Optionally run the pipeline immediately after seeding
        run_pipeline()
    elif args.run_now:
        success = run_pipeline()
        sys.exit(0 if success else 1)
    elif args.scheduler:
        start_scheduler()
    else:
        # Default behavior: Seed (if needed or first time) and then run once, then start scheduler
        logger.info("No specific CLI option selected. Running once and starting scheduler...")
        
        # Check if database needs seeding (e.g. if SQLite file doesn't exist, seed it)
        sqlite_db_path = os.path.join(config.REPORTS_DIR, "sales_reporting.db")
        if database.db_dialect == "sqlite" and not os.path.exists(sqlite_db_path):
            logger.info("SQLite database file not found. Seeding database first...")
            seed_database()
            
        run_pipeline()
        start_scheduler()

if __name__ == '__main__':
    main()
