#!/usr/bin/env python3
"""
FAERS Data Downloader and Sample Generator
Downloads real FAERS data or creates sample data for testing
"""

import os
import sys
import logging
from pathlib import Path
from data_processor import FAERSProcessor
from config import Config

# Setup logging
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format=Config.LOG_FORMAT
)
logger = logging.getLogger(__name__)

def download_latest_faers_data():
    """Download the latest FAERS quarterly data"""
    processor = FAERSProcessor()
    
    logger.info("Starting FAERS data download...")
    
    for quarter_info in Config.DEFAULT_QUARTERS:
        year = quarter_info['year']
        quarter = quarter_info['quarter']
        
        try:
            logger.info(f"Downloading {year}Q{quarter} data...")
            zip_path = processor.download_faers_data(year, quarter)
            
            logger.info(f"Extracting and loading {year}Q{quarter} data...")
            success = processor.extract_and_load_data(zip_path, year, quarter)
            
            if success:
                logger.info(f"Successfully processed {year}Q{quarter}")
            else:
                logger.error(f"Failed to process {year}Q{quarter}")
                
        except Exception as e:
            logger.error(f"Error processing {year}Q{quarter}: {str(e)}")
            logger.info("Continuing with next quarter...")
            continue
    
    # Verify data was loaded
    if processor.is_data_loaded():
        counts = processor.get_record_count()
        logger.info(f"Data loading complete! Records: {counts}")
    else:
        logger.warning("No data was successfully loaded")

def create_sample_data():
    """Create sample data for testing when real FAERS data is not available"""
    processor = FAERSProcessor()
    
    logger.info("Creating sample FAERS data for testing...")
    
    success = processor.create_sample_data()
    
    if success:
        counts = processor.get_record_count()
        logger.info(f"Sample data created successfully! Records: {counts}")
    else:
        logger.error("Failed to create sample data")

def main():
    """Main function to handle data setup"""
    Config.init_directories()
    
    if len(sys.argv) > 1 and sys.argv[1] == '--sample':
        logger.info("Creating sample data (--sample flag provided)")
        create_sample_data()
    else:
        logger.info("Attempting to download real FAERS data...")
        logger.info("If download fails, sample data will be created automatically")
        
        try:
            download_latest_faers_data()
        except Exception as e:
            logger.error(f"Failed to download real data: {str(e)}")
            logger.info("Falling back to sample data creation...")
            create_sample_data()

if __name__ == "__main__":
    main()
