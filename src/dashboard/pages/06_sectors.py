import streamlit as st
import plotly.express as px
import pandas as pd
import sqlite3
import sys
sys.path.append(r"C:\Users\Aman Karwal\nifty100_capstone\src\dashboard")
from utils.db import get_sectors, get_ratios_latest, get_companies, get_market_cap

st.set_page_config(page_title="Sector Analysis", layout="wide")
st.title("Sector Analysis")

sectors   = get_sectors()
ratios    = get_ratios_latest()
companies = get_companies()
mktcap    = get_market_cap()

# Sales data P&L se lao
DB = r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db"
conn = sqlite3.connect(DB)
latest_pl = pd.read_sql("""
    SELECT company_id, sales, net_profit
    FROM profitandloss
    WHERE year = (SELECT MAX(year) FROM profitandloss p2
                  WHERE p2.company_id = profitandloss.company_id)
""", conn)
conn.close()

latest_mkt = mktcap.sort_values("year").groupby("company_id").last().reset_index()

merged = ratios.merge(companies[["id","company_name"]], 
                       left_on="company_id", right_on="id", how="left")
merged = merged.merge(sectors[["company_id","broad_sector","sub_sector"]], 
                       on="company_id", how="left")
merged = merged.merge(latest_mkt[["company_id","market_cap_crore"]], 
                       on="company_id", how="left")
merged = merged.merge(latest_pl[["company_id","sales"]], 
                       on="company_id", how="left")

sector_list = sorted(merged["broad_sector"].dropna().unique().tolist())
selected    = st.selectbox("Select Sector", ["All"] + sector_list)

data = merged if selected == "All" else merged[merged["broad_sector"]==selected]

st.subheader("Bubble Chart — Revenue vs ROE")
plot_data = data.dropna(subset=["roe","market_cap_crore"])
if len(plot_data) > 0:
    fig = px.scatter(plot_data,
                     x="sales", y="roe",
                     size="market_cap_crore",
                     color="broad_sector",
                     hover_name="company_name",
                     title="Revenue vs ROE (bubble = Market Cap)",
                     labels={"sales":"Revenue (Cr)","roe":"ROE %"})
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No data available")

st.subheader("Sector Median KPIs")
sector_med = merged.groupby("broad_sector")[["roe","roce","npm","de_ratio"]].median().round(2)
st.dataframe(sector_med, use_container_width=True)
