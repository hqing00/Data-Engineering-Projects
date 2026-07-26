# Import library
import pandas as pd
import sqlite3
import os
import logging
import glob
from datetime import datetime
from zoneinfo import ZoneInfo

# Logging setup
logging.basicConfig(level=logging.info, format="%(asctime)s - %(levelname)s - %(message)s")

# Database config
DB_PATH = "Data/elt_project.db"
RAW_TABLE_NAME = "raw_credit_cards"
RAW_DATA_DIR = "Data/Raw"

def get_latest_raw_file(directory: str, pattern: str = "raw_credit_cards_*.csv") -> str:
    """
    Find the most recently created raw file in the given directory.
    Returns the path to the latest file
    """
    files = glob.glob(os.path.join(directory, pattern))
    
    if not files:
        raise FileNotFoundError(f"No raw files found in {directory} matching {pattern}")
    
    latest = max(files, key=os.path.getctime)
    logging.info(f"Found latest raw file: {latest}")
    return latest

def load_to_sqlite(file_path: str, db_path: str = DB_PATH, table_name: str = RAW_TABLE_NAME) -> int:
    """
    Load a CSV file into a SQLite database table.
    Uses 'append' mode so we don't overwrite historical loads.
    Returns the number of rows loaded.
    """
    logging.info(f"Loading {file_path} into {db_path} -> table: {table_name}")
    
    # Read the raw CSV
    df = pd.read_csv(file_path)
    
    # Add metadata columns
    df["_loaded_at"] = datetime.now(ZoneInfo("Asia/Kuala_Lumpur")).isoformat()
    df["_source_file"] = os.path.basename(file_path)
    
    logging.info(f"DataFrame shape {df.shape}")
    logging.info(f"Columns: {list(df.columns)}")
    
    # Ensure the database directory exists
    os.makedirs(os.path.basename(db_path), exist_ok=True)
    
    # Connect to SQLite and write
    with sqlite3.connect(db_path) as conn:
        df.to_sql(
            name=table_name,
            con=conn,
            if_exists="append", # "append" - keep history; "replace" - overwrite
            index=False
        )
    
    row_count = len(df)
    logging.info(f"Successfully loaded {row_count} rows into '{table_name}'")
    return row_count

def verify_load(db_path: str = DB_PATH, table_name:str = RAW_TABLE_NAME):
    """
    Quick sanity check - query the table and print a summary
    """
    with sqlite3.connect(db_path) as conn:
        result = pd.read_sql(f"SELECT COUNT(*) AS total_rows FROM {table_name}", conn)
        sample = pd.read_sql(f"SELECT * FROM {table_name} LIMIT 5", conn)
    print(f"\n Verification: {result['total_rows'].iloc[0]} total rows in '{table_name}'")
    print("\n Sample rows")
    print(sample.to_string(index=False))
    
if __name__ == "__main__":
    # Find the latest extracted file
    raw_file = get_latest_raw_file(RAW_DATA_DIR)
    
    # Load it into SQLite
    rows_loaded = load_to_sqlite(raw_file)
    
    # Verify it landed correctly
    verify_load()
    
    print(f"f\n Load complete. {rows_loaded} rows written to {DB_PATH}")
    