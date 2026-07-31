import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import sys
sys.path.append(r"C:\Users\Aman Karwal\nifty100_capstone\src\dashboard")
from utils.db import (get_companies, get_sectors, get_ratios_latest,
                      get_pl, get_bs, get_prosandcons)

st.set_page_config(page_title="Company Profile", layout="wide")
st.title("Company Profile")

companies = get_companies()
sectors   = get_sectors()
ratios    = get_ratios_latest()

# Search
tickers = sorted(companies["id"].dropna().tolist())
ticker  = st.selectbox("Search Company (Ticker)", tickers)

if ticker:
    comp = companies[companies["id"]==ticker]
    if len(comp) == 0:
        st.error("Ticker not found — please try another")
        st.stop()

    comp = comp.iloc[0]
    sec  = sectors[sectors["company_id"]==ticker]
    sec  = sec.iloc[0] if len(sec) > 0 else {}
    rat  = ratios[ratios["company_id"]==ticker]
    rat  = rat.iloc[0] if len(rat) > 0 else {}

    # Company Card
    st.subheader(f"{comp.get('company_name','N/A')} ({ticker})")
    st.caption(f"Sector: {sec.get('broad_sector','N/A')} | Sub-sector: {sec.get('sub_sector','N/A')}")
    if comp.get("about_company"):
        st.info(comp["about_company"][:500] + "...")

    # KPI Tiles
    c1,c2,c3,c4,c5,c6 = st.columns(6)
    def fmt(val, suffix=""):
        return f"{val:.2f}{suffix}" if pd.notna(val) else "N/A"

    c1.metric("ROE %",           fmt(rat.get("roe")))
    c2.metric("ROCE %",          fmt(rat.get("roce")))
    c3.metric("Net Profit Margin",fmt(rat.get("npm"), "%"))
    c4.metric("D/E Ratio",       fmt(rat.get("de_ratio")))
    c5.metric("Rev CAGR 5yr %",  fmt(rat.get("revenue_cagr_5yr")))
    c6.metric("FCF (Cr)",        fmt(rat.get("fcf_cr")))

    st.divider()

    # P&L Charts
    pl = get_pl(ticker)
    if len(pl) > 0:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Revenue & Net Profit")
            fig = go.Figure()
            fig.add_bar(x=pl["year"], y=pl["sales"], name="Revenue")
            fig.add_bar(x=pl["year"], y=pl["net_profit"], name="Net Profit")
            fig.update_layout(barmode="group")
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("ROE & ROCE Trend")
            all_r = ratios[ratios["company_id"]==ticker] if False else None
            import sqlite3
            conn = sqlite3.connect(r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db")
            hist = pd.read_sql(
                "SELECT year,roe,roce FROM financial_ratios_computed WHERE company_id=? ORDER BY year",
                conn, params=[ticker])
            conn.close()
            if len(hist) > 0:
                fig2 = px.line(hist, x="year", y=["roe","roce"],
                               title="ROE vs ROCE over years")
                st.plotly_chart(fig2, use_container_width=True)

    # Pros & Cons
    pc = get_prosandcons()
    pc_comp = pc[pc["company_id"]==ticker]
    if len(pc_comp) > 0:
        st.subheader("Pros & Cons")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Pros**")
            for _, row in pc_comp.iterrows():
                if pd.notna(row.get("pros")):
                    st.success(row["pros"])
        with col2:
            st.markdown("**Cons**")
            for _, row in pc_comp.iterrows():
                if pd.notna(row.get("cons")):
                    st.error(row["cons"])
