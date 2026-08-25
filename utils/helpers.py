import streamlit as st

def format_currency(val):
    """
    Format float/int value as USD currency string.
    """
    if val is None:
        return "$0.00"
    return f"${val:,.2f}"

def format_metric(val):
    """
    Format large numbers into short strings (e.g. 1.2M, 15.4K).
    """
    if val is None:
        return "0"
    if val >= 1_000_000:
        return f"{val / 1_000_000:.2f}M"
    elif val >= 1_000:
        return f"{val / 1_000:.1f}K"
    return str(val)

def render_db_status(status):
    """
    Render a clean connection badge in the sidebar.
    """
    if status.get("connected"):
        st.sidebar.success("🟢 Connected to MySQL")
    else:
        st.sidebar.error("🔴 DB Connection Failed")
        st.sidebar.info("Please verify your `.env` configuration and make sure MySQL is running.")
