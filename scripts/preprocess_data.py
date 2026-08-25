import os
import pandas as pd

def preprocess_all():
    print("========================================")
    print("   Starting EcoViz Data Preprocessing   ")
    print("========================================")
    
    # Paths
    raw_dir = "data/raw"
    processed_dir = "data/processed"
    os.makedirs(processed_dir, exist_ok=True)
    
    # 1. Customers Preprocessing
    cust_path = os.path.join(raw_dir, "customers.csv")
    if os.path.exists(cust_path):
        print("Preprocessing customers...")
        df_cust = pd.read_csv(cust_path)
        # Handle missing/duplicates
        df_cust = df_cust.drop_duplicates(subset=["customer_id"])
        df_cust["signup_date"] = pd.to_datetime(df_cust["signup_date"])
        
        # Save to processed
        df_cust.to_csv(os.path.join(processed_dir, "customers_cleaned.csv"), index=False)
        print(f"Saved cleaned customers. Shape: {df_cust.shape}")
        
    # 2. Products Preprocessing
    prod_path = os.path.join(raw_dir, "products.csv")
    if os.path.exists(prod_path):
        print("Preprocessing products...")
        df_prod = pd.read_csv(prod_path)
        df_prod = df_prod.drop_duplicates(subset=["product_id"])
        # Ensure ratings and quantities are valid
        df_prod["avg_rating"] = df_prod["avg_rating"].clip(1.0, 5.0)
        df_prod["stock_quantity"] = df_prod["stock_quantity"].clip(lower=0)
        
        df_prod.to_csv(os.path.join(processed_dir, "products_cleaned.csv"), index=False)
        print(f"Saved cleaned products. Shape: {df_prod.shape}")
        
    # 3. Transactions Preprocessing
    trans_path = os.path.join(raw_dir, "transactions.csv")
    if os.path.exists(trans_path):
        print("Preprocessing transactions...")
        df_trans = pd.read_csv(trans_path)
        df_trans = df_trans.drop_duplicates(subset=["transaction_id"])
        
        # Convert dates
        df_trans["transaction_date"] = pd.to_datetime(df_trans["transaction_date"])
        
        # Calculate derived columns
        # revenue = quantity * unit_price * (1 - discount_applied/100)
        df_trans["revenue"] = df_trans["total_amount"]
        df_trans["discount_amount"] = (
            df_trans["quantity"] * df_trans["unit_price"] * (df_trans["discount_applied"] / 100.0)
        )
        
        # profit = revenue - estimated_product_cost (assume cost = 65% of original unit price * quantity)
        df_trans["profit"] = df_trans["revenue"] - (df_trans["unit_price"] * 0.65 * df_trans["quantity"])
        
        # Derive month and year
        df_trans["month"] = df_trans["transaction_date"].dt.to_period("M").astype(str)
        df_trans["year"] = df_trans["transaction_date"].dt.year
        
        df_trans.to_csv(os.path.join(processed_dir, "transactions_cleaned.csv"), index=False)
        print(f"Saved cleaned transactions. Shape: {df_trans.shape}")
        
    # 4. Sessions Preprocessing
    sess_path = os.path.join(raw_dir, "sessions.csv")
    if os.path.exists(sess_path):
        print("Preprocessing sessions...")
        df_sess = pd.read_csv(sess_path)
        df_sess = df_sess.drop_duplicates(subset=["session_id"])
        df_sess["session_date"] = pd.to_datetime(df_sess["session_date"])
        
        df_sess.to_csv(os.path.join(processed_dir, "sessions_cleaned.csv"), index=False)
        print(f"Saved cleaned sessions. Shape: {df_sess.shape}")
        
    # 5. Reviews Preprocessing
    rev_path = os.path.join(raw_dir, "reviews.csv")
    if os.path.exists(rev_path):
        print("Preprocessing reviews...")
        df_rev = pd.read_csv(rev_path)
        df_rev = df_rev.drop_duplicates(subset=["review_id"])
        df_rev["review_date"] = pd.to_datetime(df_rev["review_date"])
        
        df_rev.to_csv(os.path.join(processed_dir, "reviews_cleaned.csv"), index=False)
        print(f"Saved cleaned reviews. Shape: {df_rev.shape}")
        
    print("\n========================================")
    print("   Preprocessing completed successfully!")
    print("========================================")

if __name__ == "__main__":
    preprocess_all()
