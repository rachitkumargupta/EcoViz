import streamlit as st
import plotly.express as px
from database.db_operations import (
    check_db_status,
    get_dashboard_kpis,
    get_top_products,
    get_sales_by_category,
    get_underperforming_products
)
from utils.helpers import format_currency, format_metric, render_db_status

# Redirect to home if state is uninitialized
if "initialized" not in st.session_state:
    st.warning("Filters not initialized. Redirecting to Overview...")
    st.switch_page("app.py")

st.set_page_config(
    page_title="Product Analysis - EcoViz",
    page_icon="📦",
    layout="wide"
)

# Custom CSS for cards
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
        font-size: 24px;
        font-weight: 700;
        color: #F8FAFC;
        margin-top: 5px;
    }
    .kpi-lbl {
        font-size: 13px;
        color: #94A3B8;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
</style>
""", unsafe_allow_html=True)

st.title("📦 Product Performance Analytics")
st.write("Analyze individual products, category shares, and identify top and underperforming merchandise.")

# Check DB connection status
db_status = check_db_status()
render_db_status(db_status)

# Sidebar active filters indicator
st.sidebar.markdown("### Active Filters")
st.sidebar.info(f"""
- **Date Range:** {st.session_state.filters['start_date']} to {st.session_state.filters['end_date']}
- **Categories:** {len(st.session_state.filters['categories'])} selected
- **Segments:** {len(st.session_state.filters['segments'])} selected
""")
st.sidebar.caption("Adjust these in the Dashboard Overview sidebar.")

# Fetch data for Product KPIs
df_sales_cat = get_sales_by_category(st.session_state.filters)
df_all_top = get_top_products(st.session_state.filters, limit=1)
kpis = get_dashboard_kpis(st.session_state.filters)

best_prod_name = "N/A"
best_prod_rev = 0.0
if not df_all_top.empty:
    best_prod_name = df_all_top.iloc[0]["product_name"]
    best_prod_rev = df_all_top.iloc[0]["revenue"]
    
best_cat_name = "N/A"
best_cat_rev = 0.0
if not df_sales_cat.empty:
    best_cat_name = df_sales_cat.iloc[0]["category"]
    best_cat_rev = df_sales_cat.iloc[0]["revenue"]

avg_prod_rev = kpis["revenue"] / kpis["products"] if kpis["products"] > 0 else 0.0

# Render Product KPIs
st.write("---")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Top Selling Product</div>
        <div class="kpi-val" title="{best_prod_name}">{best_prod_name[:20] + '..' if len(best_prod_name)>20 else best_prod_name}</div>
        <div style="font-size:12px; color:#10B981; font-weight:600; margin-top:2px;">{format_currency(best_prod_rev)}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Top Category</div>
        <div class="kpi-val">{best_cat_name}</div>
        <div style="font-size:12px; color:#10B981; font-weight:600; margin-top:2px;">{format_currency(best_cat_rev)}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Unique Products Sold</div>
        <div class="kpi-val">{format_metric(kpis['products'])}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Avg Revenue per Product</div>
        <div class="kpi-val">{format_currency(avg_prod_rev)}</div>
    </div>
    """, unsafe_allow_html=True)

# 1. Dynamic Top Products Chart
st.write("### Top Performing Products")
ranking_metric = st.selectbox(
    "Rank Top Products By:",
    options=["revenue", "quantity", "transactions"],
    format_func=lambda x: x.capitalize() + (" ($)" if x=="revenue" else " Sold" if x=="quantity" else " Count")
)

df_top = get_top_products(st.session_state.filters, ranking_column=ranking_metric, limit=10)

if not df_top.empty:
    y_col = "revenue" if ranking_metric == "revenue" else "quantity_sold" if ranking_metric == "quantity" else "transactions"
    fig_top = px.bar(
        df_top,
        x=y_col,
        y="product_name",
        orientation="h",
        title=f"Top 10 Products by {ranking_metric.capitalize()}",
        labels={y_col: ranking_metric.capitalize(), "product_name": "Product Name"},
        template="plotly_dark",
        color=y_col,
        color_continuous_scale="Teal"
    )
    fig_top.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig_top, use_container_width=True)
else:
    st.info("No product ranking data available.")

# 2. Interactive Product Table
st.write("### Product Details Explorer")
search_query = st.text_input("🔍 Search Product Name:", value="", placeholder="Type to filter table...")

# Get all products sold
df_all_prods = get_top_products(st.session_state.filters, limit=1000)

if not df_all_prods.empty:
    if search_query:
        df_all_prods = df_all_prods[df_all_prods["product_name"].str.contains(search_query, case=False)]
        
    df_all_prods_fmt = df_all_prods.copy()
    df_all_prods_fmt["revenue"] = df_all_prods_fmt["revenue"].apply(format_currency)
    df_all_prods_fmt["quantity_sold"] = df_all_prods_fmt["quantity_sold"].apply(lambda x: f"{x:,}")
    df_all_prods_fmt["transactions"] = df_all_prods_fmt["transactions"].apply(lambda x: f"{x:,}")
    
    df_all_prods_fmt.columns = ["Product Name", "Category", "Revenue ($)", "Quantity Sold", "Transactions"]
    
    st.dataframe(df_all_prods_fmt, use_container_width=True, hide_index=True)
else:
    st.info("No products found under selected filters.")

# 3. Underperforming Products Section
st.write("### ⚠️ Underperforming Products")
st.write("Products with low sales activity (revenue and unit volume) within the database. Identifying these items assists in stock optimization.")

# Get underperforming products
df_under = get_underperforming_products(st.session_state.filters, limit=10)

if not df_under.empty:
    df_under_fmt = df_under.copy()
    df_under_fmt["revenue"] = df_under_fmt["revenue"].apply(format_currency)
    df_under_fmt["quantity_sold"] = df_under_fmt["quantity_sold"].apply(lambda x: f"{x:,}")
    df_under_fmt["transactions"] = df_under_fmt["transactions"].apply(lambda x: f"{x:,}")
    
    df_under_fmt.columns = ["Product Name", "Category", "Revenue ($)", "Quantity Sold", "Transactions"]
    
    st.dataframe(df_under_fmt, use_container_width=True, hide_index=True)
else:
    st.info("No underperforming products list available.")
