import streamlit as st
import plotly.express as px
import pandas as pd
import sys, os
sys.path.append(r"C:\Users\Aman Karwal\nifty100_capstone\src\dashboard")
from utils.db import get_companies, get_sectors, get_ratios_latest

st.set_page_config(page_title="Home", layout="wide")
st.title("Industry Overview")

companies = get_companies()
sectors   = get_sectors()
ratios    = get_ratios_latest()

merged = ratios.merge(companies[["id","company_name"]], 
                       left_on="company_id", right_on="id", how="left")
merged = merged.merge(sectors[["company_id","broad_sector"]], 
                       on="company_id", how="left")

# KPI Tiles
c1,c2,c3,c4,c5,c6 = st.columns(6)
c1.metric("Total Companies", len(companies))
c2.metric("Avg ROE %",       f"{merged['roe'].mean():.1f}")
c3.metric("Median P/E",      f"{merged['pe_ratio'].median():.1f}" if 'pe_ratio' in merged.columns else "N/A")
c4.metric("Median D/E",      f"{merged['de_ratio'].median():.2f}")
c5.metric("Debt-Free Cos",   int((merged['de_ratio']==0).sum()))
c6.metric("Avg Rev CAGR 5yr",f"{merged['revenue_cagr_5yr'].mean():.1f}%" if 'revenue_cagr_5yr' in merged.columns else "N/A")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Sector Distribution")
    sec_count = sectors["broad_sector"].value_counts().reset_index()
    sec_count.columns = ["Sector", "Companies"]
    fig = px.pie(sec_count, names="Sector", values="Companies",
                 hole=0.4, title="Companies by Sector")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Top 10 by Composite Score")
    if "composite_score" in merged.columns:
        top10 = merged.nlargest(10, "composite_score")[
            ["company_id","company_name","broad_sector","composite_score","roe","de_ratio"]]
        st.dataframe(top10, use_container_width=True)
    else:
        st.info("Composite score not available")

st.subheader("ROE Distribution by Sector")
fig2 = px.box(merged.dropna(subset=["roe","broad_sector"]),
              x="broad_sector", y="roe",
              title="ROE Distribution by Sector",
              labels={"broad_sector":"Sector","roe":"ROE %"})
fig2.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig2, use_container_width=True)
