# import library
import logging
from extract import extract_credit_cards_data
from load import get_latest_raw_file, load_to_sqlite, verify_load
from transform import read_raw_credit_cards, transform, write_clean, preview

logging.basicConfig(level= logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def run_pipeline():
    print("Starting ELT Pipeline...")
    
    # Extract
    print("\n [1/3] EXTRACT")
    raw_file = extract_credit_cards_data()
    
    # Load
    print("\n [2/3] LOAD")
    rows = load_to_sqlite(raw_file)
    verify_load()
    
    # Transform
    print("\n [3/3] TRANSFORM")
    raw_df = read_raw_credit_cards()
    clean_df = transform(raw_df)
    write_clean(clean_df)
    preview()
    
    print("Pipeline complete")
    print(f"Rows extracted: {rows}")
    print(f"Rows in clean: {len(clean_df)}")

if __name__ == "__main__":
    run_pipeline()