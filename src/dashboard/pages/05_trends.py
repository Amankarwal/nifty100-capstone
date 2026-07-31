import streamlit as st
import plotly.express as px
import pandas as pd
import sqlite3
import sys
sys.path.append(r"C:\Users\Aman Karwal\nifty100_capstone\src\dashboard")
from utils.db import get_companies

st.set_page_config(page_title="Trend Analysis", layout="wide")
st.title("Trend Analysis")

companies = get_companies()
tickers   = sorted(companies["id"].dropna().tolist())
ticker    = st.selectbox("Select Company", tickers)

metrics_available = ["roe","roce","npm","de_ratio","fcf_cr",
                     "revenue_cagr_3yr","pat_cagr_3yr"]
selected_metrics  = st.multiselect("Select Metrics (max 3)", 
                                    metrics_available, 
                                    default=["roe","roce"])[:3]

if ticker and selected_metrics:
    DB = r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db"
    conn = sqlite3.connect(DB)
    hist = pd.read_sql(
        f"SELECT year, {', '.join(selected_metrics)} "
        f"FROM financial_ratios_computed WHERE company_id=? ORDER BY year",
        conn, params=[ticker])
    conn.close()

    if len(hist) == 0:
        st.warning("No data found for this company")
    else:
        fig = px.line(hist, x="year", y=selected_metrics,
                      title=f"{ticker} — Metric Trends",
                      markers=True)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(hist, use_container_width=True)
