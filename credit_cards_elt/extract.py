# Import library
import pandas as pd
import os
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Data source
SOURCE_URL = "https://raw.githubusercontent.com/syncora-ai/financial-dataset/refs/heads/main/finance_cards_data.csv"

# Output directory
RAW_DATA_DIR = "Data/Raw"

def extract_credit_cards_data(source_url: str = SOURCE_URL) -> str:
    """
    Extract credit cards data from CSV source URL.
    Save the raw file to Data/Raw with a timestamp.
    Returns the path to the saved file.
    """
    logging.info(f"Extracting from {source_url}") 
    
    # Read data into Pandas from URL
    df = pd.read_csv(source_url)
    logging.info(f"Extracted {len(df)} rows, {len(df.columns)} columns") 
    
    # Create output directory if it doesn't exist
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    
    # Save raw data with timestamp
    timestamp = datetime.now(ZoneInfo("Asia/Kuala_Lumpur")).strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(RAW_DATA_DIR, f"credit_cards_data_raw_{timestamp}.csv") 
    
    df.to_csv(output_path, index=False) 
    logging.info(f"Raw data saved to {output_path}")
    
    return output_path

if __name__ == "__main__":
    path=extract_credit_cards_data()
    print(f"Extracted complete. File saved at {path}")