import streamlit as st
import datetime
import plotly.express as px
import plotly.graph_objects as go
from database.db_operations import (
    check_db_status,
    get_dashboard_kpis,
    get_revenue_trend,
    get_sales_by_category,
    get_segment_distribution,
    get_top_products,
    get_distinct_categories,
    get_distinct_segments,
    get_distinct_countries,
    get_distinct_payment_methods
)
from utils.helpers import format_currency, format_metric, render_db_status

# Page setup
st.set_page_config(
    page_title="EcoViz - E-Commerce Analytics",
    page_icon="📊",
    layout="wide"
)

# Custom CSS for Premium Aesthetics
st.markdown("""
<style>
    .kpi-card {
        background-color: #1E293B;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
        border: 1px solid #334155;
        text-align: center;
        margin-bottom: 20px;
    }
    .kpi-val {
        font-size: 28px;
        font-weight: 700;
        color: #F8FAFC;
        margin-top: 5px;
    }
    .kpi-lbl {
        font-size: 14px;
        color: #94A3B8;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .insight-card {
        background-color: #0F172A;
        border-left: 5px solid #3B82F6;
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 12px;
        border-top: 1px solid #1E293B;
        border-bottom: 1px solid #1E293B;
        border-right: 1px solid #1E293B;
    }
</style>
""", unsafe_allow_html=True)

# App Header
st.title("EcoViz")
st.subheader("E-Commerce Visualization & Analytics")
st.write("Transforming e-commerce transactional data into actionable business insights.")

# Verify DB Status
db_status = check_db_status()
render_db_status(db_status)

if not db_status["connected"]:
    st.error("⚠️ Unable to connect to the MySQL database.")
    st.info("""
    **How to initialize the database and load the sample dataset:**
    1. Ensure MySQL server is running locally on port **3306**.
    2. Check that your credentials in the `.env` file are correct (default password is set to `password`).
    3. Open a terminal in the project directory and run the following commands:
       ```bash
       python scripts/generate_sample_data.py
       python scripts/import_data.py
       python scripts/preprocess_data.py
       ```
    4. Refresh this page once the scripts have completed successfully.
    """)
    st.stop()

# --- INITIALIZE GLOBAL FILTERS IN SESSION STATE ---
if "initialized" not in st.session_state:
    st.session_state.distinct_categories = get_distinct_categories()
    st.session_state.distinct_segments = get_distinct_segments()
    st.session_state.distinct_countries = get_distinct_countries()
    st.session_state.distinct_payment_methods = get_distinct_payment_methods()
    
    st.session_state.filters = {
        "start_date": datetime.date(2023, 1, 1),
        "end_date": datetime.date(2023, 12, 31),
        "categories": [],
        "segments": [],
        "countries": [],
        "payment_methods": []
    }
    st.session_state.initialized = True

# --- SIDEBAR FILTERS ---
st.sidebar.title("🔍 Global Filters")

# Date range selector
date_range = st.sidebar.date_input(
    "Date Range",
    value=(st.session_state.filters["start_date"], st.session_state.filters["end_date"]),
    min_value=datetime.date(2023, 1, 1),
    max_value=datetime.date(2023, 12, 31)
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    st.session_state.filters["start_date"], st.session_state.filters["end_date"] = date_range

# Multi-select filters
st.session_state.filters["categories"] = st.sidebar.multiselect(
    "Product Categories",
    options=st.session_state.distinct_categories,
    default=st.session_state.filters["categories"]
)

st.session_state.filters["segments"] = st.sidebar.multiselect(
    "Customer Segments",
    options=st.session_state.distinct_segments,
    default=st.session_state.filters["segments"]
)

st.session_state.filters["countries"] = st.sidebar.multiselect(
    "Geographic Countries",
    options=st.session_state.distinct_countries,
    default=st.session_state.filters["countries"]
)

st.session_state.filters["payment_methods"] = st.sidebar.multiselect(
    "Payment Methods",
    options=st.session_state.distinct_payment_methods,
    default=st.session_state.filters["payment_methods"]
)

# Fetch current KPI stats based on filters
kpis = get_dashboard_kpis(st.session_state.filters)

if kpis["orders"] == 0:
    st.warning("⚠️ No data matches the selected filters. Please adjust your criteria.")
    st.stop()

# --- RENDER KPI METRIC CARDS ---
st.write("---")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Total Revenue</div>
        <div class="kpi-val">{format_currency(kpis['revenue'])}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Total Transactions</div>
        <div class="kpi-val">{format_metric(kpis['orders'])}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Total Customers</div>
        <div class="kpi-val">{format_metric(kpis['customers'])}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Average Order Value</div>
        <div class="kpi-val">{format_currency(kpis['aov'])}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col5:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Conversion Rate</div>
        <div class="kpi-val">{kpis['conversion_rate']:.2f}%</div>
    </div>
    """, unsafe_allow_html=True)

# --- REVENUE TREND & SALES BY CATEGORY ---
st.write("### Sales Performance Overviews")
t_col1, t_col2 = st.columns([2, 1])

with t_col1:
    df_trend = get_revenue_trend(st.session_state.filters)
    if not df_trend.empty:
        fig_trend = px.line(
            df_trend,
            x="date",
            y="revenue",
            title="Revenue Trend Over Time",
            labels={"date": "Transaction Date", "revenue": "Revenue ($)"},
            template="plotly_dark",
            color_discrete_sequence=["#3B82F6"]
        )
        fig_trend.update_layout(
            margin=dict(l=40, r=40, t=40, b=40),
            hovermode="x unified"
        )
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.info("No trend data available for selection.")

with t_col2:
    df_cat = get_sales_by_category(st.session_state.filters)
    if not df_cat.empty:
        fig_cat = px.bar(
            df_cat,
            x="revenue",
            y="category",
            orientation="h",
            title="Revenue by Product Category",
            labels={"revenue": "Revenue ($)", "category": "Category"},
            template="plotly_dark",
            color="revenue",
            color_continuous_scale="Viridis"
        )
        fig_cat.update_layout(
            margin=dict(l=40, r=40, t=40, b=40),
            showlegend=False
        )
        st.plotly_chart(fig_cat, use_container_width=True)
    else:
        st.info("No category data available.")

# --- CUSTOMER SEGMENT & TOP PERFORMING PRODUCTS ---
st.write("### Product & Segment Breakdowns")
p_col1, p_col2 = st.columns([1, 1])

with p_col1:
    df_seg = get_segment_distribution(st.session_state.filters)
    if not df_seg.empty:
        fig_seg = px.pie(
            df_seg,
            names="segment",
            values="revenue",
            title="Revenue Contribution by Segment",
            template="plotly_dark",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_seg.update_layout(margin=dict(l=40, r=40, t=40, b=40))
        st.plotly_chart(fig_seg, use_container_width=True)
    else:
        st.info("No segment data available.")

with p_col2:
    df_top_prod = get_top_products(st.session_state.filters, limit=5)
    st.write("#### Top 5 Performing Products")
    if not df_top_prod.empty:
        # Format table columns
        df_top_prod_fmt = df_top_prod.copy()
        df_top_prod_fmt["revenue"] = df_top_prod_fmt["revenue"].apply(format_currency)
        df_top_prod_fmt["quantity_sold"] = df_top_prod_fmt["quantity_sold"].apply(lambda x: f"{x:,}")
        df_top_prod_fmt.columns = ["Product Name", "Category", "Total Revenue", "Units Sold", "Transactions"]
        st.dataframe(df_top_prod_fmt, use_container_width=True, hide_index=True)
    else:
        st.info("No product data available.")

# --- KEY BUSINESS INSIGHTS SECTION ---
st.write("---")
st.write("## Key Business Insights")

# Generate dynamic insights based on data
def display_insights():
    df_cat_ins = get_sales_by_category(st.session_state.filters)
    df_seg_ins = get_segment_distribution(st.session_state.filters)
    df_prod_ins = get_top_products(st.session_state.filters, limit=1)
    
    insights = []
    
    if not df_cat_ins.empty:
        top_cat = df_cat_ins.iloc[0]["category"]
        top_cat_rev = df_cat_ins.iloc[0]["revenue"]
        cat_pct = (top_cat_rev / kpis["revenue"]) * 100
        insights.append(f"📦 **Top Category Contribution:** `{top_cat}` is the highest revenue generating category, contributing **{cat_pct:.1f}%** ({format_currency(top_cat_rev)}) of all sales under these filters.")
        
    if not df_seg_ins.empty:
        # Find segment with max average spend
        df_seg_sorted = df_seg_ins.sort_values(by="avg_spend", ascending=False)
        top_val_seg = df_seg_sorted.iloc[0]["segment"]
        top_val_spend = df_seg_sorted.iloc[0]["avg_spend"]
        insights.append(f"💎 **High Value Segmentation:** The `{top_val_seg}` customer segment has the highest transaction size, averaging **{format_currency(top_val_spend)}** per purchase.")
        
    if not df_prod_ins.empty:
        top_prod_name = df_prod_ins.iloc[0]["product_name"]
        top_prod_rev = df_prod_ins.iloc[0]["revenue"]
        prod_pct = (top_prod_rev / kpis["revenue"]) * 100
        insights.append(f"🔥 **Product Concentration:** The top-performing product `{top_prod_name}` accounts for **{prod_pct:.2f}%** of total filtered revenue.")
        
    insights.append(f"⚡ **Conversion Efficiency:** The store conversion rate stands at **{kpis['conversion_rate']:.2f}%** with users averaging **{int(kpis['avg_session_duration'])} seconds** browsing duration per session.")
    
    for ins in insights:
        st.markdown(f'<div class="insight-card">{ins}</div>', unsafe_allow_html=True)

display_insights()
