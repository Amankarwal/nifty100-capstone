import streamlit as st
import pandas as pd
import sys
sys.path.append(r"C:\Users\Aman Karwal\nifty100_capstone\src\dashboard")
from utils.db import get_companies, get_documents

st.set_page_config(page_title="Annual Reports", layout="wide")
st.title("Annual Reports Repository")

companies = get_companies()
documents = get_documents()

tickers = sorted(companies["id"].dropna().tolist())
ticker  = st.selectbox("Select Company", tickers)

if ticker:
    comp_docs = documents[documents["company_id"]==ticker].sort_values(
        "Year", ascending=False)
    comp_name = companies[companies["id"]==ticker]["company_name"].values
    st.subheader(f"Annual Reports — {comp_name[0] if len(comp_name)>0 else ticker}")

    if len(comp_docs) == 0:
        st.warning("No annual reports found for this company")
    else:
        for _, row in comp_docs.iterrows():
            year = row.get("Year","N/A")
            url  = row.get("Annual_Report","")
            if pd.notna(url) and str(url).startswith("http"):
                st.markdown(f"**{year}** — [Open Report]({url})")
            else:
                st.markdown(f"**{year}** — :red[Report unavailable]")
