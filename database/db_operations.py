import os
import pandas as pd
import mysql.connector
from database.db_config import get_db_connection, DB_NAME

# --- SCHEMA INITIALIZATION & CRUD ---

def init_schema(schema_file_path="database/schema.sql"):
    """
    Read the schema.sql file and initialize/create database tables and indexes.
    """
    conn = get_db_connection(use_db=False)
    cursor = conn.cursor()
    
    print(f"Reading schema definition from {schema_file_path}...")
    with open(schema_file_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()
        
    queries = schema_sql.split(';')
    
    for query in queries:
        clean_query = query.strip()
        if not clean_query:
            continue
        try:
            cursor.execute(clean_query)
            conn.commit()
        except mysql.connector.Error as err:
            print(f"Note/Error during query execution: {err.msg}")
            
    cursor.close()
    conn.close()
    print("Schema initialization completed.")

def bulk_insert_customers(df):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    INSERT IGNORE INTO customers 
    (customer_id, signup_date, age, gender, country, segment, is_churned, lifetime_value, email_opt_in, has_app)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    data = [
        (
            row.customer_id,
            str(row.signup_date),
            int(row.age),
            row.gender,
            row.country,
            row.segment,
            int(row.is_churned),
            float(row.lifetime_value),
            int(row.email_opt_in),
            int(row.has_app)
        )
        for row in df.itertuples()
    ]
    cursor.executemany(query, data)
    conn.commit()
    inserted_count = cursor.rowcount
    cursor.close()
    conn.close()
    print(f"Customers imported successfully. Affected rows: {inserted_count}")
    return inserted_count

def bulk_insert_products(df):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    INSERT IGNORE INTO products
    (product_id, product_name, category, brand, price, avg_rating, num_ratings, stock_quantity, discount_pct, is_featured, weight_kg)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    data = [
        (
            row.product_id,
            row.product_name,
            row.category,
            row.brand,
            float(row.price),
            float(row.avg_rating),
            int(row.num_ratings),
            int(row.stock_quantity),
            int(row.discount_pct),
            int(row.is_featured),
            float(row.weight_kg)
        )
        for row in df.itertuples()
    ]
    cursor.executemany(query, data)
    conn.commit()
    inserted_count = cursor.rowcount
    cursor.close()
    conn.close()
    print(f"Products imported successfully. Affected rows: {inserted_count}")
    return inserted_count

def bulk_insert_reviews(df):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    INSERT IGNORE INTO reviews
    (review_id, customer_id, product_id, review_date, rating, review_text, helpful_votes, verified_purchase)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    data = [
        (
            row.review_id,
            row.customer_id,
            row.product_id,
            str(row.review_date),
            int(row.rating),
            row.review_text,
            int(row.helpful_votes),
            int(row.verified_purchase)
        )
        for row in df.itertuples()
    ]
    cursor.executemany(query, data)
    conn.commit()
    inserted_count = cursor.rowcount
    cursor.close()
    conn.close()
    print(f"Reviews imported successfully. Affected rows: {inserted_count}")
    return inserted_count

def bulk_insert_sessions(df):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    INSERT IGNORE INTO sessions
    (session_id, customer_id, session_date, device, channel, duration_seconds, pages_viewed, converted, bounced, cart_additions)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    data = [
        (
            row.session_id,
            row.customer_id,
            str(row.session_date),
            row.device,
            row.channel,
            int(row.duration_seconds),
            int(row.pages_viewed),
            int(row.converted),
            int(row.bounced),
            int(row.cart_additions)
        )
        for row in df.itertuples()
    ]
    cursor.executemany(query, data)
    conn.commit()
    inserted_count = cursor.rowcount
    cursor.close()
    conn.close()
    print(f"Sessions imported successfully. Affected rows: {inserted_count}")
    return inserted_count

def bulk_insert_transactions(df):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = """
    INSERT IGNORE INTO transactions
    (transaction_id, customer_id, product_id, transaction_date, quantity, unit_price, total_amount, discount_applied, status, payment_method, shipping_cost)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    data = [
        (
            row.transaction_id,
            row.customer_id,
            row.product_id,
            str(row.transaction_date),
            int(row.quantity),
            float(row.unit_price),
            float(row.total_amount),
            int(row.discount_applied),
            row.status,
            row.payment_method,
            float(row.shipping_cost)
        )
        for row in df.itertuples()
    ]
    cursor.executemany(query, data)
    conn.commit()
    inserted_count = cursor.rowcount
    cursor.close()
    conn.close()
    print(f"Transactions imported successfully. Affected rows: {inserted_count}")
    return inserted_count

def check_db_status():
    status = {"connected": False, "counts": {}, "error": None}
    try:
        conn = get_db_connection()
        status["connected"] = True
        cursor = conn.cursor()
        
        tables = ["customers", "products", "reviews", "sessions", "transactions"]
        for table in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table};")
                count = cursor.fetchone()[0]
                status["counts"][table] = count
            except mysql.connector.Error:
                status["counts"][table] = 0
                
        cursor.close()
        conn.close()
    except Exception as e:
        status["error"] = str(e)
    return status

def fetch_data(query, params=None):
    conn = get_db_connection()
    try:
        df = pd.read_sql(query, conn, params=params)
        return df
    finally:
        conn.close()


# --- PARAMETERIZED FILTERING HELPER ---

def build_filter_clause(filters=None):
    """
    Build WHERE clause and parameter list based on filter dict.
    Filters: start_date, end_date, categories, segments, countries, payment_methods
    """
    clauses = []
    params = []
    
    if not filters:
        return "", params
        
    if "start_date" in filters and filters["start_date"]:
        clauses.append("t.transaction_date >= %s")
        params.append(filters["start_date"])
        
    if "end_date" in filters and filters["end_date"]:
        clauses.append("t.transaction_date <= %s")
        params.append(filters["end_date"])
        
    if "categories" in filters and filters["categories"]:
        in_placeholders = ", ".join(["%s"] * len(filters["categories"]))
        clauses.append(f"p.category IN ({in_placeholders})")
        params.extend(filters["categories"])
        
    if "segments" in filters and filters["segments"]:
        in_placeholders = ", ".join(["%s"] * len(filters["segments"]))
        clauses.append(f"c.segment IN ({in_placeholders})")
        params.extend(filters["segments"])
        
    if "countries" in filters and filters["countries"]:
        in_placeholders = ", ".join(["%s"] * len(filters["countries"]))
        clauses.append(f"c.country IN ({in_placeholders})")
        params.extend(filters["countries"])
        
    if "payment_methods" in filters and filters["payment_methods"]:
        in_placeholders = ", ".join(["%s"] * len(filters["payment_methods"]))
        clauses.append(f"t.payment_method IN ({in_placeholders})")
        params.extend(filters["payment_methods"])
        
    where_clause = ""
    if clauses:
        where_clause = "AND " + " AND ".join(clauses)
        
    return where_clause, params


# --- ADVANCED ANALYTICAL QUERIES ---

def get_dashboard_kpis(filters=None):
    """
    Fetch high-level KPIs: Revenue, Transactions, Customers, Products, Average Order Value
    """
    where_clause, params = build_filter_clause(filters)
    
    # KPIs from Transactions (Completed only)
    query_tx = f"""
    SELECT 
        COALESCE(SUM(t.total_amount), 0) as total_revenue,
        COUNT(t.transaction_id) as total_orders,
        COUNT(DISTINCT t.customer_id) as active_customers,
        COUNT(DISTINCT t.product_id) as unique_products_sold,
        COALESCE(AVG(t.total_amount), 0) as avg_order_value
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    JOIN customers c ON t.customer_id = c.customer_id
    WHERE t.status = 'completed' {where_clause}
    """
    df_tx = fetch_data(query_tx, params)
    
    # Sessions KPIs (Sessions are customer-bound but not product-bound)
    # We apply filters for customer country/segment if applicable.
    sess_clauses = []
    sess_params = []
    
    if filters:
        if "start_date" in filters and filters["start_date"]:
            sess_clauses.append("s.session_date >= %s")
            sess_params.append(filters["start_date"])
        if "end_date" in filters and filters["end_date"]:
            sess_clauses.append("s.session_date <= %s")
            sess_params.append(filters["end_date"])
        if "segments" in filters and filters["segments"]:
            in_placeholders = ", ".join(["%s"] * len(filters["segments"]))
            sess_clauses.append(f"c.segment IN ({in_placeholders})")
            sess_params.extend(filters["segments"])
        if "countries" in filters and filters["countries"]:
            in_placeholders = ", ".join(["%s"] * len(filters["countries"]))
            sess_clauses.append(f"c.country IN ({in_placeholders})")
            sess_params.extend(filters["countries"])
            
    sess_where = "WHERE " + " AND ".join(sess_clauses) if sess_clauses else ""
    
    query_sess = f"""
    SELECT 
        COUNT(s.session_id) as total_sessions,
        COALESCE(SUM(s.converted), 0) as converted_sessions,
        COALESCE(AVG(s.duration_seconds), 0) as avg_duration,
        (SUM(s.converted) / COUNT(*)) * 100 as conversion_rate
    FROM sessions s
    JOIN customers c ON s.customer_id = c.customer_id
    {sess_where}
    """
    df_sess = fetch_data(query_sess, sess_params)
    
    # Merge results
    result = {
        "revenue": float(df_tx["total_revenue"].iloc[0]),
        "orders": int(df_tx["total_orders"].iloc[0]),
        "customers": int(df_tx["active_customers"].iloc[0]),
        "products": int(df_tx["unique_products_sold"].iloc[0]),
        "aov": float(df_tx["avg_order_value"].iloc[0]),
        "sessions": int(df_sess["total_sessions"].iloc[0]) if not df_sess.empty else 0,
        "conversion_rate": float(df_sess["conversion_rate"].iloc[0]) if not df_sess.empty and df_sess["conversion_rate"].iloc[0] is not None else 0.0,
        "avg_session_duration": float(df_sess["avg_duration"].iloc[0]) if not df_sess.empty and df_sess["avg_duration"].iloc[0] is not None else 0.0
    }
    return result

def get_revenue_trend(filters=None):
    where_clause, params = build_filter_clause(filters)
    query = f"""
    SELECT 
        DATE(t.transaction_date) as date,
        SUM(t.total_amount) as revenue,
        COUNT(t.transaction_id) as orders
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    JOIN customers c ON t.customer_id = c.customer_id
    WHERE t.status = 'completed' {where_clause}
    GROUP BY DATE(t.transaction_date)
    ORDER BY date
    """
    return fetch_data(query, params)

def get_sales_by_category(filters=None):
    where_clause, params = build_filter_clause(filters)
    query = f"""
    SELECT 
        p.category,
        SUM(t.total_amount) as revenue,
        COUNT(t.transaction_id) as transactions,
        SUM(t.quantity) as quantity_sold
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    JOIN customers c ON t.customer_id = c.customer_id
    WHERE t.status = 'completed' {where_clause}
    GROUP BY p.category
    ORDER BY revenue DESC
    """
    return fetch_data(query, params)

def get_segment_distribution(filters=None):
    where_clause, params = build_filter_clause(filters)
    query = f"""
    SELECT 
        c.segment,
        SUM(t.total_amount) as revenue,
        COUNT(t.transaction_id) as transactions,
        AVG(t.total_amount) as avg_spend
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    JOIN customers c ON t.customer_id = c.customer_id
    WHERE t.status = 'completed' {where_clause}
    GROUP BY c.segment
    ORDER BY revenue DESC
    """
    return fetch_data(query, params)

def get_top_products(filters=None, ranking_column="revenue", limit=10):
    where_clause, params = build_filter_clause(filters)
    
    # Map friendly filter parameter to column name
    column_map = {
        "revenue": "SUM(t.total_amount)",
        "quantity": "SUM(t.quantity)",
        "transactions": "COUNT(t.transaction_id)"
    }
    order_by = column_map.get(ranking_column, "SUM(t.total_amount)")
    
    query = f"""
    SELECT 
        p.product_name,
        p.category,
        SUM(t.total_amount) as revenue,
        SUM(t.quantity) as quantity_sold,
        COUNT(t.transaction_id) as transactions
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    JOIN customers c ON t.customer_id = c.customer_id
    WHERE t.status = 'completed' {where_clause}
    GROUP BY p.product_name, p.category
    ORDER BY {order_by} DESC
    LIMIT {limit}
    """
    return fetch_data(query, params)

def get_underperforming_products(filters=None, limit=10):
    where_clause, params = build_filter_clause(filters)
    query = f"""
    SELECT 
        p.product_name,
        p.category,
        COALESCE(SUM(t.total_amount), 0) as revenue,
        COALESCE(SUM(t.quantity), 0) as quantity_sold,
        COALESCE(COUNT(t.transaction_id), 0) as transactions
    FROM products p
    LEFT JOIN transactions t ON p.product_id = t.product_id AND t.status = 'completed'
    LEFT JOIN customers c ON t.customer_id = c.customer_id
    -- Note: Since it's LEFT JOIN, filtering on p (products) requires using where_clause directly
    -- Let's construct a direct filter query
    WHERE 1=1 
    -- We filter products by category directly if applicable
    {f"AND p.category IN ({', '.join(['%s']*len(filters['categories']))})" if filters and "categories" in filters and filters["categories"] else ""}
    GROUP BY p.product_name, p.category
    ORDER BY revenue ASC, transactions ASC
    LIMIT {limit}
    """
    # Exclude non-product filters for this left join to keep it correct
    p_params = []
    if filters and "categories" in filters and filters["categories"]:
        p_params.extend(filters["categories"])
    return fetch_data(query, p_params)

def get_geographic_sales(filters=None):
    where_clause, params = build_filter_clause(filters)
    query = f"""
    SELECT 
        c.country,
        SUM(t.total_amount) as revenue,
        COUNT(t.transaction_id) as transactions
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    JOIN customers c ON t.customer_id = c.customer_id
    WHERE t.status = 'completed' {where_clause}
    GROUP BY c.country
    ORDER BY revenue DESC
    """
    return fetch_data(query, params)

def get_payment_behavior(filters=None):
    where_clause, params = build_filter_clause(filters)
    query = f"""
    SELECT 
        t.payment_method,
        SUM(t.total_amount) as revenue,
        COUNT(t.transaction_id) as transactions
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    JOIN customers c ON t.customer_id = c.customer_id
    WHERE t.status = 'completed' {where_clause}
    GROUP BY t.payment_method
    ORDER BY transactions DESC
    """
    return fetch_data(query, params)

def get_customer_purchase_frequency(filters=None):
    where_clause, params = build_filter_clause(filters)
    query = f"""
    SELECT purchase_count, COUNT(*) as customer_count
    FROM (
        SELECT t.customer_id, COUNT(t.transaction_id) as purchase_count
        FROM transactions t
        JOIN products p ON t.product_id = p.product_id
        JOIN customers c ON t.customer_id = c.customer_id
        WHERE t.status = 'completed' {where_clause}
        GROUP BY t.customer_id
    ) sub
    GROUP BY purchase_count
    ORDER BY purchase_count
    """
    return fetch_data(query, params)

def get_top_customers(filters=None, limit=10):
    where_clause, params = build_filter_clause(filters)
    query = f"""
    SELECT 
        c.customer_id,
        c.segment,
        c.country,
        COUNT(t.transaction_id) as transactions,
        SUM(t.total_amount) as total_spend
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    JOIN customers c ON t.customer_id = c.customer_id
    WHERE t.status = 'completed' {where_clause}
    GROUP BY c.customer_id, c.segment, c.country
    ORDER BY total_spend DESC
    LIMIT {limit}
    """
    return fetch_data(query, params)

def get_repeat_customer_rate(filters=None):
    """
    Percentage of buyers with > 1 purchase
    """
    where_clause, params = build_filter_clause(filters)
    query = f"""
    WITH customer_purchases AS (
        SELECT t.customer_id, COUNT(t.transaction_id) as purchase_count
        FROM transactions t
        JOIN products p ON t.product_id = p.product_id
        JOIN customers c ON t.customer_id = c.customer_id
        WHERE t.status = 'completed' {where_clause}
        GROUP BY t.customer_id
    )
    SELECT
        COALESCE((COUNT(CASE WHEN purchase_count > 1 THEN 1 END) / COUNT(*)) * 100, 0) as repeat_rate
    FROM customer_purchases
    """
    df = fetch_data(query, params)
    return float(df["repeat_rate"].iloc[0]) if not df.empty else 0.0

def get_session_analytics(filters=None):
    """
    Detailed session aggregations by device and channel
    """
    clauses = []
    params = []
    
    if filters:
        if "start_date" in filters and filters["start_date"]:
            clauses.append("s.session_date >= %s")
            params.append(filters["start_date"])
        if "end_date" in filters and filters["end_date"]:
            clauses.append("s.session_date <= %s")
            params.append(filters["end_date"])
        if "segments" in filters and filters["segments"]:
            in_placeholders = ", ".join(["%s"] * len(filters["segments"]))
            clauses.append(f"c.segment IN ({in_placeholders})")
            params.extend(filters["segments"])
        if "countries" in filters and filters["countries"]:
            in_placeholders = ", ".join(["%s"] * len(filters["countries"]))
            clauses.append(f"c.country IN ({in_placeholders})")
            params.extend(filters["countries"])
            
    where_clause = "WHERE " + " AND ".join(clauses) if clauses else ""
    
    query_device = f"""
    SELECT 
        s.device,
        COUNT(*) as total_sessions,
        SUM(s.converted) as conversions,
        (SUM(s.converted)/COUNT(*))*100 as conversion_rate,
        AVG(s.duration_seconds) as avg_duration_sec
    FROM sessions s
    JOIN customers c ON s.customer_id = c.customer_id
    {where_clause}
    GROUP BY s.device
    """
    df_device = fetch_data(query_device, params)
    
    query_channel = f"""
    SELECT 
        s.channel,
        COUNT(*) as total_sessions,
        SUM(s.converted) as conversions,
        (SUM(s.converted)/COUNT(*))*100 as conversion_rate,
        AVG(s.duration_seconds) as avg_duration_sec
    FROM sessions s
    JOIN customers c ON s.customer_id = c.customer_id
    {where_clause}
    GROUP BY s.channel
    """
    df_channel = fetch_data(query_channel, params)
    
    return df_device, df_channel

# --- DISTINCT FILTER LISTS FOR UI SELECTBOXES ---

def get_distinct_categories():
    query = "SELECT DISTINCT category FROM products WHERE category IS NOT NULL ORDER BY category;"
    return [row[0] for row in fetch_data(query).values]

def get_distinct_segments():
    query = "SELECT DISTINCT segment FROM customers WHERE segment IS NOT NULL ORDER BY segment;"
    return [row[0] for row in fetch_data(query).values]

def get_distinct_countries():
    query = "SELECT DISTINCT country FROM customers WHERE country IS NOT NULL ORDER BY country;"
    return [row[0] for row in fetch_data(query).values]

def get_distinct_payment_methods():
    query = "SELECT DISTINCT payment_method FROM transactions WHERE payment_method IS NOT NULL ORDER BY payment_method;"
    return [row[0] for row in fetch_data(query).values]
