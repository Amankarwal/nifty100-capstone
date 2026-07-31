import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import sys
sys.path.append(r"C:\Users\Aman Karwal\nifty100_capstone\src\dashboard")
from utils.db import get_peers, get_ratios_latest, get_companies

st.set_page_config(page_title="Peer Comparison", layout="wide")
st.title("Peer Comparison")

peers   = get_peers()
ratios  = get_ratios_latest()
companies = get_companies()

groups = sorted(peers["peer_group_name"].dropna().unique().tolist())
selected_group = st.selectbox("Select Peer Group", groups)

if selected_group:
    group_members = peers[peers["peer_group_name"]==selected_group]["company_id"].tolist()
    benchmark     = peers[(peers["peer_group_name"]==selected_group) & 
                          (peers["is_benchmark"]==1)]["company_id"].tolist()
    benchmark_id  = benchmark[0] if benchmark else group_members[0]

    group_ratios = ratios[ratios["company_id"].isin(group_members)].copy()
    group_ratios = group_ratios.merge(
        companies[["id","company_name"]], left_on="company_id", right_on="id", how="left")

    metrics = ["roe","roce","npm","de_ratio","revenue_cagr_5yr",
               "pat_cagr_5yr","fcf_cr","asset_turnover"]
    metrics = [m for m in metrics if m in group_ratios.columns]

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Radar Chart")
        fig = go.Figure()
        avg_vals = [group_ratios[m].mean() for m in metrics]
        fig.add_trace(go.Scatterpolar(
            r=avg_vals, theta=metrics, fill="toself", name="Group Average"))

        ticker = st.selectbox("Compare Company", group_members)
        comp_vals = group_ratios[group_ratios["company_id"]==ticker][metrics].values
        if len(comp_vals) > 0:
            fig.add_trace(go.Scatterpolar(
                r=comp_vals[0].tolist(), theta=metrics, fill="toself", name=ticker))

        fig.update_layout(polar=dict(radialaxis=dict(visible=True)))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("KPI Comparison Table")
        show = ["company_id","company_name"] + metrics
        show = [c for c in show if c in group_ratios.columns]
        styled = group_ratios[show].sort_values("roe", ascending=False)
        st.dataframe(styled, use_container_width=True)
