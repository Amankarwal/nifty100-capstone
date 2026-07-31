import streamlit as st

st.set_page_config(
    page_title="Nifty 100 Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📊 Nifty 100 Financial Intelligence Platform")
st.markdown("### Welcome! Use the sidebar to navigate.")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Companies", "92")
col2.metric("KPIs", "50+")
col3.metric("Years of Data", "13")
col4.metric("Peer Groups", "11")

st.info("Navigate using the sidebar pages to explore the platform.")

st.markdown("""
**Available Screens:**
- **Home** — Industry overview and top performers
- **Company Profile** — Deep dive into any company
- **Screener** — Filter companies by financial metrics
- **Peer Comparison** — Compare within peer groups
- **Trend Analysis** — 10-year financial trends
- **Sector Analysis** — Sector-wise bubble charts
- **Capital Allocation** — How companies use cash
- **Annual Reports** — Direct links to BSE filings
""")
