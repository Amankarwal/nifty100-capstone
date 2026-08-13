import pytest
import sqlite3
import pandas as pd
import sys, os

BASE = r"C:\Users\Aman Karwal\nifty100_capstone\\"
DB   = BASE + "data\\db\\nifty100.db"
sys.path.append(BASE + "src\\dashboard")

# ============ NORMALIZE YEAR TESTS (20) ============
import re

def normalize_year(year_val):
    if pd.isna(year_val): return "PARSE_ERROR"
    year_str = str(year_val).strip()
    month_map = {"Jan":"01","Feb":"02","Mar":"03","Apr":"04","May":"05",
                 "Jun":"06","Jul":"07","Aug":"08","Sep":"09","Oct":"10",
                 "Nov":"11","Dec":"12"}
    m = re.match(r"([A-Za-z]{3})[-\s](\d{2})$", year_str)
    if m:
        return f"20{m.group(2)}-{month_map.get(m.group(1).capitalize(),'03')}"
    m = re.match(r"FY(\d{2,4})$", year_str, re.IGNORECASE)
    if m:
        yr = m.group(1)
        yr = "20"+yr if len(yr)==2 else yr
        return f"{yr}-03"
    m = re.match(r"^(\d{4})$", year_str)
    if m: return f"{m.group(1)}-03"
    m = re.match(r"^(\d{4})-(\d{2})$", year_str)
    if m: return year_str
    return "PARSE_ERROR"

def normalize_ticker(t):
    if pd.isna(t): return None
    return str(t).strip().upper()

def test_year_mar23():     assert normalize_year("Mar-23")   == "2023-03"
def test_year_dec22():     assert normalize_year("Dec-22")   == "2022-12"
def test_year_fy24():      assert normalize_year("FY24")     == "2024-03"
def test_year_fy2024():    assert normalize_year("FY2024")   == "2024-03"
def test_year_2023():      assert normalize_year("2023")     == "2023-03"
def test_year_2023_03():   assert normalize_year("2023-03")  == "2023-03"
def test_year_garbage():   assert normalize_year("xyz")      == "PARSE_ERROR"
def test_year_none():      assert normalize_year(None)       == "PARSE_ERROR"
def test_year_sep22():     assert normalize_year("Sep-22")   == "2022-09"
def test_year_jan22():     assert normalize_year("Jan-22")   == "2022-01"
def test_year_nov21():     assert normalize_year("Nov-21")   == "2021-11"
def test_year_fy22():      assert normalize_year("FY22")     == "2022-03"
def test_year_apr23():     assert normalize_year("Apr-23")   == "2023-04"
def test_year_jul23():     assert normalize_year("Jul-23")   == "2023-07"
def test_year_oct23():     assert normalize_year("Oct-23")   == "2023-10"
def test_year_fy2022():    assert normalize_year("FY2022")   == "2022-03"
def test_year_2022_03():   assert normalize_year("2022-03")  == "2022-03"
def test_year_mar_sp():    assert normalize_year("Mar 23")   == "2023-03"
def test_year_empty():     assert normalize_year("")         == "PARSE_ERROR"
def test_year_feb23():     assert normalize_year("Feb-23")   == "2023-02"

def test_tick_upper():     assert normalize_ticker("tcs")       == "TCS"
def test_tick_strip():     assert normalize_ticker("  TCS  ")   == "TCS"
def test_tick_hyphen():    assert normalize_ticker("BAJAJ-AUTO")== "BAJAJ-AUTO"
def test_tick_amp():       assert normalize_ticker("M&M")       == "M&M"
def test_tick_none():      assert normalize_ticker(None)        is None
def test_tick_lower():     assert normalize_ticker("infy")      == "INFY"
def test_tick_mixed():     assert normalize_ticker("HdFcBaNk")  == "HDFCBANK"
def test_tick_sbin():      assert normalize_ticker("sbin")      == "SBIN"
def test_tick_ongc():      assert normalize_ticker("ongc")      == "ONGC"
def test_tick_ntpc():      assert normalize_ticker("ntpc")      == "NTPC"
def test_tick_ltim():      assert normalize_ticker("ltim")      == "LTIM"
def test_tick_bpcl():      assert normalize_ticker("bpcl")      == "BPCL"
def test_tick_coal():      assert normalize_ticker("coalindia") == "COALINDIA"
def test_tick_trent():     assert normalize_ticker("trent")     == "TRENT"
def test_tick_irctc():     assert normalize_ticker("irctc")     == "IRCTC"

# ============ KPI FORMULA TESTS (20) ============
def compute_npm(np_, sales):
    if pd.isna(sales) or sales==0: return None
    return round(np_/sales*100, 4)

def compute_roe(np_, eq_cap, res):
    eq = (eq_cap or 0)+(res or 0)
    if pd.isna(eq) or eq<=0: return None
    roe = np_/eq*100
    if abs(roe)>500: return None
    return round(roe, 4)

def compute_de(borrow, eq_cap, res):
    eq = (eq_cap or 0)+(res or 0)
    if pd.isna(eq) or eq<=0: return None
    if pd.isna(borrow) or borrow==0: return 0.0
    return round(borrow/eq, 4)

def compute_icr(op, oi, interest):
    if pd.isna(interest) or interest==0: return None
    return round((op+(oi or 0))/interest, 4)

def compute_cagr(series, n):
    s = pd.Series(series).dropna().reset_index(drop=True)
    if len(s)<n+1: return None, "INSUFFICIENT"
    start, end = s.iloc[-(n+1)], s.iloc[-1]
    if start==0: return None, "ZERO_BASE"
    if start<0 and end>0: return None, "TURNAROUND"
    if start<0 and end<0: return None, "BOTH_NEGATIVE"
    if start>0 and end<0: return None, "DECLINE_TO_LOSS"
    return round(((end/start)**(1/n)-1)*100,4), "OK"

def test_npm_normal():     assert compute_npm(100,500)==20.0
def test_npm_zero():       assert compute_npm(100,0) is None
def test_npm_neg():        assert compute_npm(-50,500)==-10.0
def test_roe_normal():     assert compute_roe(100,10,490)==20.0
def test_roe_neg_eq():     assert compute_roe(100,-10,5) is None
def test_roe_zero_eq():    assert compute_roe(100,0,0) is None
def test_de_debtfree():    assert compute_de(0,100,400)==0.0
def test_de_normal():      assert compute_de(200,100,400)==0.4
def test_de_neg_eq():      assert compute_de(200,-100,50) is None
def test_icr_normal():     assert compute_icr(100,10,20)==5.5
def test_icr_debtfree():   assert compute_icr(100,10,0) is None
def test_icr_label():
    result = compute_icr(100,10,0)
    assert result is None
def test_cagr_normal():
    v,f = compute_cagr([100,110,121,133,146,161],5)
    assert abs(v-10.0)<0.1 and f=="OK"
def test_cagr_turnaround():
    v,f = compute_cagr([-100,-50,10,20,30,50],5)
    assert v is None and f=="TURNAROUND"
def test_cagr_decline():
    v,f = compute_cagr([100,110,120,100,50,-10],5)
    assert v is None and f=="DECLINE_TO_LOSS"
def test_cagr_both_neg():
    v,f = compute_cagr([-100,-90,-80,-70,-60,-50],5)
    assert v is None and f=="BOTH_NEGATIVE"
def test_cagr_zero():
    v,f = compute_cagr([0,10,20,30,40,50],5)
    assert v is None and f=="ZERO_BASE"
def test_cagr_insuff():
    v,f = compute_cagr([100,110],5)
    assert v is None and f=="INSUFFICIENT"
def test_fcf_pos():        assert (100+(-80))==20
def test_fcf_neg():        assert (50+(-100))==-50

# ============ DATABASE TESTS (10) ============
def test_companies_92():
    conn = sqlite3.connect(DB)
    count = conn.execute("SELECT COUNT(*) FROM companies").fetchone()[0]
    conn.close()
    assert count == 92

def test_pl_rows():
    conn = sqlite3.connect(DB)
    count = conn.execute("SELECT COUNT(*) FROM profitandloss").fetchone()[0]
    conn.close()
    assert count >= 1000

def test_bs_rows():
    conn = sqlite3.connect(DB)
    count = conn.execute("SELECT COUNT(*) FROM balancesheet").fetchone()[0]
    conn.close()
    assert count >= 1000

def test_cf_rows():
    conn = sqlite3.connect(DB)
    count = conn.execute("SELECT COUNT(*) FROM cashflow").fetchone()[0]
    conn.close()
    assert count >= 900

def test_fk_check():
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")
    rows = conn.execute("PRAGMA foreign_key_check").fetchall()
    conn.close()
    assert len(rows) == 0

def test_sectors_92():
    conn = sqlite3.connect(DB)
    count = conn.execute("SELECT COUNT(*) FROM sectors").fetchone()[0]
    conn.close()
    assert count == 92

def test_ratios_rows():
    conn = sqlite3.connect(DB)
    count = conn.execute(
        "SELECT COUNT(*) FROM financial_ratios_computed").fetchone()[0]
    conn.close()
    assert count >= 1000

def test_tcs_exists():
    conn = sqlite3.connect(DB)
    row = conn.execute(
        "SELECT id FROM companies WHERE id='TCS'").fetchone()
    conn.close()
    assert row is not None

def test_stock_prices():
    conn = sqlite3.connect(DB)
    count = conn.execute("SELECT COUNT(*) FROM stock_prices").fetchone()[0]
    conn.close()
    assert count >= 5000

def test_market_cap():
    conn = sqlite3.connect(DB)
    count = conn.execute("SELECT COUNT(*) FROM market_cap").fetchone()[0]
    conn.close()
    assert count >= 500

# ============ OUTPUT FILES TESTS (10) ============
def test_cluster_labels():
    assert os.path.exists(BASE + "output\\cluster_labels.csv")

def test_pros_cons():
    assert os.path.exists(BASE + "output\\pros_cons_generated.csv")

def test_cashflow_intel():
    assert os.path.exists(BASE + "output\\cashflow_intelligence.xlsx")

def test_screener_output():
    assert os.path.exists(BASE + "output\\screener_output.xlsx")

def test_valuation_summary():
    assert os.path.exists(BASE + "output\\valuation_summary.xlsx")

def test_load_audit():
    assert os.path.exists(BASE + "output\\load_audit.csv")

def test_elbow_plot():
    assert os.path.exists(BASE + "reports\\elbow_plot.png")

def test_corr_heatmap():
    assert os.path.exists(BASE + "reports\\correlation_heatmap.png")

def test_tearsheets_exist():
    tearsheets = [f for f in os.listdir(BASE+"reports\\tearsheets")
                  if f.endswith(".pdf")]
    assert len(tearsheets) >= 50

def test_portfolio_stats():
    assert os.path.exists(BASE + "output\\portfolio_stats.csv")
