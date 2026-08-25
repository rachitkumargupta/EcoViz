# EcoViz – E-Commerce Visualization & Analytics

EcoViz is a professional student-level data analytics dashboard that transforms raw e-commerce clickstream and transactional data into actionable business insights. It connects a Python-Streamlit frontend to a MySQL relational database to provide high-performance, dynamic visualizations and dynamic business insights.

## Technology Stack

- **Frontend UI & Visualization:** Python, Streamlit, Plotly, HTML/CSS
- **Data Engineering:** Pandas, NumPy
- **Database Layer:** MySQL, `mysql-connector-python`
- **Configuration & Security:** `python-dotenv`

---

## Project Structure

```
EcoViz/
├── app.py                      # Dashboard Overview landing page
├── requirements.txt            # Python dependencies list
├── README.md                   # Project documentation
├── .env.example                # Template database credentials
├── .env                        # Active local database credentials
├── .gitignore                  # Git untracked pattern definitions
│
├── data/
│   ├── raw/                    # Raw generated datasets
│   └── processed/              # Preprocessed & engineered datasets
│
├── database/
│   ├── db_config.py            # MySQL database configuration
│   ├── db_operations.py        # Parameterized analytical queries
│   └── schema.sql              # Relational SQL table definitions
│
├── pages/
│   ├── 1_sales_analysis.py     # Sales trend & transaction performance
│   ├── 2_product_analysis.py    # Product rankings, details explorer
│   └── 3_customer_analysis.py   # Segmentation & session analytics
│
├── scripts/
│   ├── generate_sample_data.py # Reproducible dataset generator (seed: 42)
│   ├── import_data.py          # Relational DB importer pipeline
│   └── preprocess_data.py      # Pandas data cleaner & feature engineer
│
└── utils/
    └── helpers.py              # Metric formatting & UI indicators
```

---

## Setup & Execution Guide

### 1. Create Virtual Environment
Run these commands in your project directory:
```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Database Environment
Create a copy of `.env.example` named `.env` and fill in your MySQL server details:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=password
DB_NAME=ecoviz_db
```

### 4. Run the Data Pipeline
Execute the pipeline scripts in order:

1. **Generate Sample Data**: Creates 5 relational CSV files in `data/raw/` mimicking the Kaggle dataset structure.
   ```bash
   python scripts/generate_sample_data.py
   ```
2. **Import to MySQL**: Connects to the database server, generates the schema, and loads the CSV data into tables.
   ```bash
   python scripts/import_data.py
   ```
3. **Run Preprocessing**: Cleans files using Pandas and saves the results in `data/processed/`.
   ```bash
   python scripts/preprocess_data.py
   ```

### 5. Start the Dashboard
```bash
streamlit run app.py
```

---

## Analytics Features (Phase 2)

1. **Dashboard Overview (app.py)**
   - High-level KPIs: Total Revenue, Transactions, Active Customers, AOV, Conversion Rate.
   - Interactive charts: Daily Revenue Trend line, Horizontal bar of Sales by Category, Pie of Segment Contribution, Top Products table.
   - **Dynamic Key Business Insights**: Contextual textual insights computed on-the-fly directly from actual database query results.

2. **Sales & Revenue Analysis (pages/1_sales_analysis.py)**
   - Metrics: Revenue, Transactions, AOV, Units Sold.
   - Time-series tracking: Daily Revenue trends, Monthly revenue aggregations.
   - Demographic distribution of transactions by Country.
   - Payment method transaction shares.

3. **Product Performance (pages/2_product_analysis.py)**
   - KPI metrics: Best Performing Product, Top Category, Active SKU count.
   - Custom top rankings: Top 10 products sorted dynamically by Revenue, Quantity, or Transactions.
   - Dynamic search explorer table.
   - **Underperforming report**: Displays bottom items with low transactions/revenue to optimize stock.

4. **Customer Behavior & Session Analytics (pages/3_customer_analysis.py)**
   - Customer KPIs: Total Customers, Average Customer Spend, Repeat Customer rate, Avg Orders per Customer.
   - Segment metrics comparing VIP, Premium, and Regular customers.
   - High-value customer table.
   - Purchase frequency histogram.
   - **Session Conversion analytics**: Sessions, conversions, bounce rates, and avg durations segmented by device types and traffic acquisition channels.
