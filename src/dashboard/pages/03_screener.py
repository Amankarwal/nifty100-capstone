import streamlit as st
import pandas as pd
import sys
sys.path.append(r"C:\Users\Aman Karwal\nifty100_capstone\src\dashboard")
from utils.db import get_companies, get_sectors, get_ratios_latest

st.set_page_config(page_title="Screener", layout="wide")
st.title("Investment Screener")

companies = get_companies()
sectors   = get_sectors()
ratios    = get_ratios_latest()

merged = ratios.merge(companies[["id","company_name"]], 
                       left_on="company_id", right_on="id", how="left")
merged = merged.merge(sectors[["company_id","broad_sector"]], 
                       on="company_id", how="left")

# Composite score add karo
import sqlite3
BASE = r"C:\Users\Aman Karwal\nifty100_capstone\\"
try:
    scored_df = pd.read_csv(BASE + "output\\screener_output.xlsx")
except:
    scored_df = pd.DataFrame()

# Sidebar filters
st.sidebar.header("Filters")
roe_min      = st.sidebar.slider("ROE % (min)",            0.0,  50.0,  0.0)
de_max       = st.sidebar.slider("D/E Ratio (max)",         0.0,  10.0,  5.0)
npm_min      = st.sidebar.slider("Net Profit Margin (min)", 0.0,  30.0,  0.0)
rev_cagr_min = st.sidebar.slider("Rev CAGR 5yr % (min)",  -20.0, 40.0,  0.0)
pat_cagr_min = st.sidebar.slider("PAT CAGR 5yr % (min)",  -20.0, 50.0,  0.0)
pe_max       = st.sidebar.slider("P/E Ratio (max)",         0.0, 100.0, 100.0)
div_min      = st.sidebar.slider("Dividend Yield % (min)",  0.0,  10.0,  0.0)

# Preset buttons
st.subheader("Preset Screeners")
col1,col2,col3,col4,col5,col6 = st.columns(6)
col1.button("Quality")
col2.button("Value")
col3.button("Growth")
col4.button("Dividend")
col5.button("Debt-Free")
col6.button("Turnaround")

st.divider()

# Apply filters
result = merged.copy()
result = result[result["roe"].fillna(0)              >= roe_min]
result = result[result["de_ratio"].fillna(99)        <= de_max]
result = result[result["npm"].fillna(0)              >= npm_min]
result = result[result["revenue_cagr_5yr"].fillna(0) >= rev_cagr_min]
result = result[result["pat_cagr_5yr"].fillna(0)     >= pat_cagr_min]

if "pe_ratio" in result.columns:
    result = result[result["pe_ratio"].fillna(999) <= pe_max]
if "dividend_yield_pct" in result.columns:
    result = result[result["dividend_yield_pct"].fillna(0) >= div_min]

# Show columns jo exist karte hain — composite_score optional
show_cols = ["company_id","company_name","broad_sector",
             "roe","de_ratio","npm","revenue_cagr_5yr","pat_cagr_5yr"]
show_cols = [c for c in show_cols if c in result.columns]

st.markdown(f"**{len(result)} companies match your filters**")
st.dataframe(
    result[show_cols].sort_values("roe", ascending=False).reset_index(drop=True),
    use_container_width=True)

# CSV Download
csv = result[show_cols].to_csv(index=False)
st.download_button(
    label="Download CSV",
    data=csv,
    file_name="screener_results.csv",
    mime="text/csv"
)
