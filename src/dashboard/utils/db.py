import sqlite3
import pandas as pd
import streamlit as st

DB = r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db"

@st.cache_data(ttl=600)
def get_companies():
    conn = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM companies", conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_sectors():
    conn = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM sectors", conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_ratios_latest():
    conn = sqlite3.connect(DB)
    df = pd.read_sql("""
        SELECT f.* FROM financial_ratios_computed f
        WHERE year = (
            SELECT MAX(year) FROM financial_ratios_computed f2
            WHERE f2.company_id = f.company_id)
    """, conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_ratios_all():
    conn = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM financial_ratios_computed", conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_pl(ticker):
    conn = sqlite3.connect(DB)
    df = pd.read_sql(
        "SELECT * FROM profitandloss WHERE company_id=? ORDER BY year",
        conn, params=[ticker])
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_bs(ticker):
    conn = sqlite3.connect(DB)
    df = pd.read_sql(
        "SELECT * FROM balancesheet WHERE company_id=? ORDER BY year",
        conn, params=[ticker])
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_cf(ticker):
    conn = sqlite3.connect(DB)
    df = pd.read_sql(
        "SELECT * FROM cashflow WHERE company_id=? ORDER BY year",
        conn, params=[ticker])
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_peers():
    conn = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM peer_groups", conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_market_cap():
    conn = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM market_cap", conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_capital_allocation():
    BASE = r"C:\Users\Aman Karwal\nifty100_capstone\\"
    try:
        return pd.read_csv(BASE + "output\\capital_allocation.csv")
    except:
        return pd.DataFrame()

@st.cache_data(ttl=600)
def get_prosandcons():
    conn = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM prosandcons", conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_documents():
    conn = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM documents", conn)
    conn.close()
    return df
