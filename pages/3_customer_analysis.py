import streamlit as st
import plotly.express as px
from database.db_operations import (
    check_db_status,
    get_dashboard_kpis,
    get_segment_distribution,
    get_top_customers,
    get_repeat_customer_rate,
    get_customer_purchase_frequency,
    get_geographic_sales,
    get_session_analytics
)
from utils.helpers import format_currency, format_metric, render_db_status

# Redirect to home if state is uninitialized
if "initialized" not in st.session_state:
    st.warning("Filters not initialized. Redirecting to Overview...")
    st.switch_page("app.py")

st.set_page_config(
    page_title="Customer Analysis - EcoViz",
    page_icon="👤",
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

st.title("👤 Customer Behavior Analytics")
st.write("Understand your customer base: segments, purchase frequencies, top spenders, and conversion funnels.")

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

# Fetch Customer KPIs
kpis = get_dashboard_kpis(st.session_state.filters)
repeat_rate = get_repeat_customer_rate(st.session_state.filters)
avg_cust_spend = kpis["revenue"] / kpis["customers"] if kpis["customers"] > 0 else 0.0
avg_tx_cust = kpis["orders"] / kpis["customers"] if kpis["customers"] > 0 else 0.0

# Render Customer KPIs
st.write("---")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Active Customers</div>
        <div class="kpi-val">{format_metric(kpis['customers'])}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Avg Spend per Customer</div>
        <div class="kpi-val">{format_currency(avg_cust_spend)}</div>
    </div>
    """, unsafe_allow_html=True)
    
with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Repeat Customer Rate</div>
        <div class="kpi-val">{repeat_rate:.2f}%</div>
    </div>
    """, unsafe_allow_html=True)
    
with col4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-lbl">Avg Orders per Customer</div>
        <div class="kpi-val">{avg_tx_cust:.2f}</div>
    </div>
    """, unsafe_allow_html=True)

# 1. Customer Segment Analysis
st.write("### Segment Performance comparison")
df_seg = get_segment_distribution(st.session_state.filters)
if not df_seg.empty:
    col_s1, col_s2 = st.columns([1, 1])
    with col_s1:
        fig_seg_rev = px.bar(
            df_seg,
            x="segment",
            y="revenue",
            title="Revenue Contribution by Customer Segment",
            labels={"segment": "Segment", "revenue": "Total Revenue ($)"},
            template="plotly_dark",
            color="segment",
            color_discrete_sequence=px.colors.qualitative.Safe
        )
        st.plotly_chart(fig_seg_rev, use_container_width=True)
        
    with col_s2:
        fig_seg_avg = px.bar(
            df_seg,
            x="segment",
            y="avg_spend",
            title="Average Order Value by Segment",
            labels={"segment": "Segment", "avg_spend": "Average Spend ($)"},
            template="plotly_dark",
            color="segment",
            color_discrete_sequence=px.colors.qualitative.Safe
        )
        st.plotly_chart(fig_seg_avg, use_container_width=True)
else:
    st.info("No segment distribution data available.")

# 2. Top Customers & Purchase Frequency
st.write("### Spender Value & Purchase Frequencies")
col_c1, col_c2 = st.columns([1, 1])

with col_c1:
    st.write("#### Top 10 Valued Customers")
    df_top_cust = get_top_customers(st.session_state.filters, limit=10)
    if not df_top_cust.empty:
        df_top_cust_fmt = df_top_cust.copy()
        df_top_cust_fmt["total_spend"] = df_top_cust_fmt["total_spend"].apply(format_currency)
        df_top_cust_fmt.columns = ["Customer ID", "Segment", "Country", "Transactions", "Total Spending"]
        st.dataframe(df_top_cust_fmt, use_container_width=True, hide_index=True)
    else:
        st.info("No customer spender data available.")
        
with col_c2:
    df_freq = get_customer_purchase_frequency(st.session_state.filters)
    if not df_freq.empty:
        fig_freq = px.bar(
            df_freq,
            x="purchase_count",
            y="customer_count",
            title="Customer Distribution by Purchase Count",
            labels={"purchase_count": "Transactions per Customer", "customer_count": "Number of Customers"},
            template="plotly_dark",
            color_discrete_sequence=["#F59E0B"]
        )
        st.plotly_chart(fig_freq, use_container_width=True)
    else:
        st.info("No purchase frequency details available.")

# 3. Session & Conversion Analysis
st.write("---")
st.write("## 🌐 Session & Conversion Analytics")
st.write("Examine user interaction metrics: session duration, bounces, and conversion efficiency across platforms.")

df_device, df_channel = get_session_analytics(st.session_state.filters)

col_v1, col_v2 = st.columns([1, 1])

with col_v1:
    st.write("#### Device Conversion Share")
    if not df_device.empty:
        # Format columns
        df_device_fmt = df_device.copy()
        df_device_fmt["conversion_rate"] = df_device_fmt["conversion_rate"].apply(lambda x: f"{x:.2f}%")
        df_device_fmt["avg_duration_sec"] = df_device_fmt["avg_duration_sec"].apply(lambda x: f"{int(x)}s")
        df_device_fmt.columns = ["Device Type", "Sessions", "Conversions", "Conversion Rate", "Avg Duration"]
        st.dataframe(df_device_fmt, use_container_width=True, hide_index=True)
        
        fig_dev = px.bar(
            df_device,
            x="device",
            y="total_sessions",
            color="conversions",
            title="Total Sessions and Conversions by Device",
            labels={"device": "Device", "total_sessions": "Sessions"},
            template="plotly_dark",
            color_continuous_scale="Mint"
        )
        st.plotly_chart(fig_dev, use_container_width=True)
    else:
        st.info("No device session metrics found.")

with col_v2:
    st.write("#### Channel Traffic Performance")
    if not df_channel.empty:
        df_channel_fmt = df_channel.copy()
        df_channel_fmt["conversion_rate"] = df_channel_fmt["conversion_rate"].apply(lambda x: f"{x:.2f}%")
        df_channel_fmt["avg_duration_sec"] = df_channel_fmt["avg_duration_sec"].apply(lambda x: f"{int(x)}s")
        df_channel_fmt.columns = ["Traffic Channel", "Sessions", "Conversions", "Conversion Rate", "Avg Duration"]
        st.dataframe(df_channel_fmt, use_container_width=True, hide_index=True)
        
        fig_chan = px.bar(
            df_channel,
            x="channel",
            y="conversion_rate",
            title="Conversion Rate (%) by Traffic Channel",
            labels={"channel": "Channel", "conversion_rate": "Conversion Rate (%)"},
            template="plotly_dark",
            color="conversion_rate",
            color_continuous_scale="Sunset"
        )
        st.plotly_chart(fig_chan, use_container_width=True)
    else:
        st.info("No channel traffic metrics found.")
