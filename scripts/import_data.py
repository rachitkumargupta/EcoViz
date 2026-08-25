import os
import sys
import pandas as pd

# Add root folder to sys.path so we can import from database/
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_config import create_database_if_not_exists
from database.db_operations import (
    init_schema,
    bulk_insert_customers,
    bulk_insert_products,
    bulk_insert_reviews,
    bulk_insert_sessions,
    bulk_insert_transactions
)

def run_import():
    print("========================================")
    print("   Starting EcoViz Data Import Pipeline  ")
    print("========================================")
    
    # 1. Verify files exist
    files_to_check = {
        "customers": "data/raw/customers.csv",
        "products": "data/raw/products.csv",
        "reviews": "data/raw/reviews.csv",
        "sessions": "data/raw/sessions.csv",
        "transactions": "data/raw/transactions.csv"
    }
    
    missing_files = []
    for table_name, file_path in files_to_check.items():
        if not os.path.exists(file_path):
            missing_files.append(file_path)
            
    if missing_files:
        print(f"Error: Missing raw CSV files: {missing_files}")
        print("Please run 'python scripts/generate_sample_data.py' first.")
        sys.exit(1)
        
    # 2. Verify/Create Database
    print("Step 1: Verifying MySQL database exists...")
    try:
        create_database_if_not_exists()
    except Exception as e:
        print(f"Failed to connect or create database. Make sure MySQL is running and password is correct: {e}")
        sys.exit(1)
        
    # 3. Initialize schema
    print("\nStep 2: Generating database schema...")
    init_schema("database/schema.sql")
    
    # 4. Load & Import Data
    print("\nStep 3: Loading raw CSVs and importing into database...")
    
    # Products (Insert first to respect FKs in transactions/reviews)
    print("\nImporting products...")
    df_products = pd.read_csv(files_to_check["products"])
    bulk_insert_products(df_products)
    
    # Customers (Insert next to respect FKs)
    print("\nImporting customers...")
    df_customers = pd.read_csv(files_to_check["customers"])
    bulk_insert_customers(df_customers)
    
    # Reviews
    print("\nImporting reviews...")
    df_reviews = pd.read_csv(files_to_check["reviews"])
    bulk_insert_reviews(df_reviews)
    
    # Sessions
    print("\nImporting sessions...")
    df_sessions = pd.read_csv(files_to_check["sessions"])
    bulk_insert_sessions(df_sessions)
    
    # Transactions
    print("\nImporting transactions...")
    df_transactions = pd.read_csv(files_to_check["transactions"])
    bulk_insert_transactions(df_transactions)
    
    print("\n========================================")
    print("   Import completed successfully!      ")
    print("========================================")

if __name__ == "__main__":
    run_import()
