-- Schema definition for EcoViz database

CREATE DATABASE IF NOT EXISTS ecoviz_db;
USE ecoviz_db;

-- 1. Customers Table
CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    signup_date DATE,
    age INT,
    gender VARCHAR(50),
    country VARCHAR(10),
    segment VARCHAR(50),
    is_churned INT,
    lifetime_value DECIMAL(12, 2),
    email_opt_in INT,
    has_app INT
);

-- 2. Products Table
CREATE TABLE IF NOT EXISTS products (
    product_id VARCHAR(50) PRIMARY KEY,
    product_name VARCHAR(255),
    category VARCHAR(100),
    brand VARCHAR(100),
    price DECIMAL(10, 2),
    avg_rating DECIMAL(3, 2),
    num_ratings INT,
    stock_quantity INT,
    discount_pct INT,
    is_featured INT,
    weight_kg DECIMAL(10, 2)
);

-- 3. Reviews Table
CREATE TABLE IF NOT EXISTS reviews (
    review_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50),
    product_id VARCHAR(50),
    review_date DATE,
    rating INT,
    review_text TEXT,
    helpful_votes INT,
    verified_purchase INT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- 4. Sessions Table
CREATE TABLE IF NOT EXISTS sessions (
    session_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50),
    session_date DATETIME,
    device VARCHAR(50),
    channel VARCHAR(50),
    duration_seconds INT,
    pages_viewed INT,
    converted INT,
    bounced INT,
    cart_additions INT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- 5. Transactions Table
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50),
    product_id VARCHAR(50),
    transaction_date DATETIME,
    quantity INT,
    unit_price DECIMAL(10, 2),
    total_amount DECIMAL(12, 2),
    discount_applied INT,
    status VARCHAR(50),
    payment_method VARCHAR(50),
    shipping_cost DECIMAL(10, 2),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- Optimization Indexes for Analytics
CREATE INDEX idx_transactions_date ON transactions(transaction_date);
CREATE INDEX idx_transactions_customer ON transactions(customer_id);
CREATE INDEX idx_transactions_product ON transactions(product_id);
CREATE INDEX idx_sessions_date ON sessions(session_date);
CREATE INDEX idx_products_category ON products(category);
