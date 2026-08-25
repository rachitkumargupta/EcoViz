import streamlit as st
import plotly.express as px
from database.db_operations import (
    check_db_status,
    get_dashboard_kpis,
    get_revenue_trend,
    get_sales_by_category,
    get_geographic_sales,
    get_payment_behavior
)
from utils.helpers import format_currency, format_metric, render_db_status

# Redirect to home if state is uninitialized
if "initialized" not in st.session_state:
    st.warning("Filters not initialized. Redirecting to Overview...")
    st.switch_page("app.py")

st.set_page_config(
    page_title="Sales Analysis - EcoViz",
    page_icon="📈",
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
</style>
""", unsafe_allow_html=True)

st.title("📈 Sales & Revenue Analysis")
st.write("Examine revenue trends, order distributions, geographic sales, and payment behaviors.")

# Check DB connection status
db_status = check_db_status()
render_db_status(db_status)

# Sidebar indicator
st.sidebar.markdown("### Active Filters")
st.sidebar.info(f"""
- **Date Range:** {st.session_state.filters['start_date']} to {st.session_state.filters['end_date']}
- **Categories:** {len(st.session_state.filters['categories'])} selected
- **Segments:** {len(st.session_state.filters['segments'])} selected
- **Countries:** {len(st.session_state.filters['countries'])} selected
""")
st.sidebar.caption("Adjust these in the Dashboard Overview sidebar.")

# Fetch filtered KPIs
kpis = get_dashboard_kpis(st.session_state.filters)

# RENDER KPIs
st.write("---")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Filtered Revenue</div>
        <div class="kpi-val">{format_currency(kpis['revenue'])}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Transactions</div>
        <div class="kpi-val">{format_metric(kpis['orders'])}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Average Order Value</div>
        <div class="kpi-val">{format_currency(kpis['aov'])}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col4:
    # Estimate units sold
    df_cat = get_sales_by_category(st.session_state.filters)
    total_qty = int(df_cat["quantity_sold"].sum()) if not df_cat.empty else 0
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Quantity Sold</div>
        <div class="kpi-val">{format_metric(total_qty)}</div>
    </div>
    """, unsafe_allow_html=True)

# 1. Sales Trend
st.write("### Revenue Trends")
df_trend = get_revenue_trend(st.session_state.filters)
if not df_trend.empty:
    fig_trend = px.line(
        df_trend,
        x="date",
        y="revenue",
        title="Daily Revenue Trend",
        labels={"date": "Date", "revenue": "Revenue ($)"},
        template="plotly_dark",
        color_discrete_sequence=["#10B981"]
    )
    st.plotly_chart(fig_trend, use_container_width=True)

# 2. Monthly Revenue and Category contribution
col_m1, col_m2 = st.columns([1, 1])

with col_m1:
    # Construct monthly revenue from daily trend
    if not df_trend.empty:
        df_trend["month"] = pd.to_datetime(df_trend["date"]).dt.to_period("M").astype(str)
        df_month = df_trend.groupby("month")["revenue"].sum().reset_index()
        fig_month = px.bar(
            df_month,
            x="month",
            y="revenue",
            title="Monthly Revenue Distribution",
            labels={"month": "Month", "revenue": "Revenue ($)"},
            template="plotly_dark",
            color="revenue",
            color_continuous_scale="Cividis"
        )
        st.plotly_chart(fig_month, use_container_width=True)
    else:
        st.info("No monthly trend data available.")

with col_m2:
    df_cat = get_sales_by_category(st.session_state.filters)
    if not df_cat.empty:
        fig_cat = px.bar(
            df_cat,
            x="category",
            y="revenue",
            title="Category Revenue Performance",
            labels={"category": "Product Category", "revenue": "Revenue ($)"},
            template="plotly_dark",
            color="category",
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        st.plotly_chart(fig_cat, use_container_width=True)
    else:
        st.info("No category details available.")

# 3. Geography and Payment methods
col_g1, col_g2 = st.columns([1, 1])

with col_g1:
    df_geo = get_geographic_sales(st.session_state.filters)
    if not df_geo.empty:
        fig_geo = px.bar(
            df_geo,
            x="country",
            y="revenue",
            title="Revenue Contribution by Country",
            labels={"country": "Country", "revenue": "Revenue ($)"},
            template="plotly_dark",
            color="revenue",
            color_continuous_scale="Purples"
        )
        st.plotly_chart(fig_geo, use_container_width=True)
    else:
        st.info("No geographic sales data available.")

with col_g2:
    df_pay = get_payment_behavior(st.session_state.filters)
    if not df_pay.empty:
        fig_pay = px.pie(
            df_pay,
            names="payment_method",
            values="transactions",
            title="Transaction Share by Payment Method",
            template="plotly_dark",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Safe
        )
        st.plotly_chart(fig_pay, use_container_width=True)
    else:
        st.info("No payment method data available.")
