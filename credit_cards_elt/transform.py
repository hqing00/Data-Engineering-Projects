# Import library
import pandas as pd
import sqlite3
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

logging.basicConfig(level=logging.INFO, format= "%(asctime)s - %(levelname)s - %(message)s")

# Database config
DB_PATH = "Data/elt_project.db"
RAW_TABLE = "raw_credit_cards"
CLEAN_TABLE = "clean_credit_cards"

def read_raw_credit_cards(db_path: str = DB_PATH, table: str = RAW_TABLE) -> pd.DataFrame:
    """
    Read the raw table from SQLite
    """
    logging.info(f"Reading raw data from '{table}'...")
    
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql(f"SELECT * FROM {table}", conn)
        
        logging.info(f"Loaded {len(df)} rows from {table}")
        return df

def transform(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply all transformations to the raw DataFrame
    Returns a clean DataFrame ready for analysis
    """
    logging.info("Starting Transformation...")
    
    # Rename columns
    df.columns = (df.columns
                  .str.strip()
                  .str.lower()
                  .str.replace(" ", "_"))
    logging.info("Rename columns")
    
    # Drop metadata columns
    cols = ["_loaded_at", "_source_file"]
    df = df.drop(columns = cols, errors = "ignore")

    # Drop rows with null
    before = len(df)
    df = df.dropna()
    after = len(df)
    logging.info(f"Dropped {before - after} rows with null data")

    # Separate month and year from expires and acct_open_date
    df[["expires_month", "expires_year"]] = df["expires"].str.split("/", expand=True)
    df[["acct_open_month", "acct_open_year"]] = df["acct_open_date"].str.split("/", expand=True)
    df = df.drop(columns = ["expires", "acct_open_date"])
    
    # Clean credit_limit
    df["credit_limit"] = (
        df["credit_limit"]
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .astype(int)
    )
    
    # Add transformation metadata
    df["_transformed_at"] = datetime.now(ZoneInfo("Asia/Kuala_Lumpur")).isoformat()
    
    logging.info(f"Transformation complete. Final shape: {df.shape}")
    logging.info(f"Columns: {list(df.columns)}")
    
    return df

def write_clean(df: pd.DataFrame, db_path: str = DB_PATH, table:str = CLEAN_TABLE):
    """
    Write the transformed DataFrame to a clean table.
    Replaces on each run (clean layer should always reflect latest logic)
    """
    logging.info(f"Writing {len(df)} rows to '{table}'...")
    
    with sqlite3.connect(db_path) as conn:
        df.to_sql(
            name=table,
            con=conn,
            if_exists="replace",
            index=False
        )
    
    logging.info(f"Clean data written to '{table}'")

def preview(db_path: str = DB_PATH, table: str = CLEAN_TABLE):
    """
    Preview the clean table
    """
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql(
            f"SELECT * FROM {table} WHERE card_brand = 'Discover' ORDER BY expires_month",
            conn
        )
    
    print("\n Preview - Discover credit card:")
    print(df.to_string(index=False))

if __name__ == "__main__":
    # Read -> Transform -> Write
    raw_df = read_raw_credit_cards()
    clean_df = transform(raw_df)
    write_clean(clean_df)
    preview()
    
    print(f"Transform completed. Clean table ready in {DB_PATH}")