import streamlit as st
import plotly.express as px
import pandas as pd
import sys
sys.path.append(r"C:\Users\Aman Karwal\nifty100_capstone\src\dashboard")
from utils.db import get_capital_allocation, get_companies

st.set_page_config(page_title="Capital Allocation", layout="wide")
st.title("Capital Allocation Map")

cap   = get_capital_allocation()
comps = get_companies()

if len(cap) == 0:
    st.warning("Capital allocation data not found")
    st.stop()

# Latest year
latest_cap = cap.sort_values("year").groupby("company_id").last().reset_index()
latest_cap = latest_cap.merge(comps[["id","company_name"]], 
                               left_on="company_id", right_on="id", how="left")
latest_cap["count"] = 1

st.subheader("Capital Allocation Pattern — All 92 Companies")
fig = px.treemap(latest_cap, path=["pattern_label","company_id"],
                 values="count", title="Capital Allocation Treemap",
                 color="pattern_label")
st.plotly_chart(fig, use_container_width=True)

st.subheader("Pattern Distribution")
pat_count = latest_cap["pattern_label"].value_counts().reset_index()
pat_count.columns = ["Pattern","Companies"]
st.dataframe(pat_count, use_container_width=True)

selected_pattern = st.selectbox("Select Pattern to see companies",
                                  latest_cap["pattern_label"].unique().tolist())
st.dataframe(latest_cap[latest_cap["pattern_label"]==selected_pattern][
    ["company_id","company_name","cfo_sign","cfi_sign","cff_sign"]],
    use_container_width=True)
