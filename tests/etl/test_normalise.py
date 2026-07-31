"""
ETL Unit Tests — Nifty 100 Capstone
Sprint 1 | Aman Karwal | July 2026
"""
import pytest
import sys
import os

# ============================================
# NORMALIZE YEAR TESTS (20 tests)
# ============================================
def normalize_year(year_val):
    import re
    import pandas as pd
    if pd.isna(year_val):
        return "PARSE_ERROR"
    year_str = str(year_val).strip()
    month_map = {
        "Jan":"01","Feb":"02","Mar":"03","Apr":"04",
        "May":"05","Jun":"06","Jul":"07","Aug":"08",
        "Sep":"09","Oct":"10","Nov":"11","Dec":"12"
    }
    m = re.match(r"([A-Za-z]{3})[-\s](\d{2})$", year_str)
    if m:
        return f"20{m.group(2)}-{month_map.get(m.group(1).capitalize(), '03')}"
    m = re.match(r"([A-Za-z]+)[-\s](\d{4})$", year_str)
    if m:
        return f"{m.group(2)}-{month_map.get(m.group(1)[:3].capitalize(), '03')}"
    m = re.match(r"FY(\d{2,4})$", year_str, re.IGNORECASE)
    if m:
        yr = m.group(1)
        yr = "20" + yr if len(yr) == 2 else yr
        return f"{yr}-03"
    m = re.match(r"^(\d{4})$", year_str)
    if m:
        return f"{m.group(1)}-03"
    m = re.match(r"^(\d{4})-(\d{2})$", year_str)
    if m:
        return year_str
    return "PARSE_ERROR"

def normalize_ticker(ticker):
    import pandas as pd
    if pd.isna(ticker):
        return None
    return str(ticker).strip().upper()

# --- normalize_year tests ---
def test_year_mar23():     assert normalize_year("Mar-23")    == "2023-03"
def test_year_mar_space(): assert normalize_year("Mar 23")    == "2023-03"
def test_year_fy24():      assert normalize_year("FY24")      == "2024-03"
def test_year_fy2024():    assert normalize_year("FY2024")    == "2024-03"
def test_year_dec22():     assert normalize_year("Dec-22")    == "2022-12"
def test_year_jun23():     assert normalize_year("Jun-23")    == "2023-06"
def test_year_int2023():   assert normalize_year("2023")      == "2023-03"
def test_year_already():   assert normalize_year("2023-03")   == "2023-03"
def test_year_march():     assert normalize_year("March-2023")== "2023-03"
def test_year_garbage():   assert normalize_year("garbage")   == "PARSE_ERROR"
def test_year_none():      assert normalize_year(None)        == "PARSE_ERROR"
def test_year_sep22():     assert normalize_year("Sep-22")    == "2022-09"
def test_year_jan22():     assert normalize_year("Jan-22")    == "2022-01"
def test_year_apr23():     assert normalize_year("Apr-23")    == "2023-04"
def test_year_nov21():     assert normalize_year("Nov-21")    == "2021-11"
def test_year_fy22():      assert normalize_year("FY22")      == "2022-03"
def test_year_fy2022():    assert normalize_year("FY2022")    == "2022-03"
def test_year_2022_03():   assert normalize_year("2022-03")   == "2022-03"
def test_year_empty():     assert normalize_year("")           == "PARSE_ERROR"
def test_year_oct23():     assert normalize_year("Oct-23")    == "2023-10"

# --- normalize_ticker tests ---
def test_ticker_upper():   assert normalize_ticker("tcs")        == "TCS"
def test_ticker_strip():   assert normalize_ticker("  TCS  ")    == "TCS"
def test_ticker_both():    assert normalize_ticker(" infy ")     == "INFY"
def test_ticker_hyphen():  assert normalize_ticker("BAJAJ-AUTO") == "BAJAJ-AUTO"
def test_ticker_amp():     assert normalize_ticker("M&M")        == "M&M"
def test_ticker_none():    assert normalize_ticker(None)         is None
def test_ticker_mixed():   assert normalize_ticker("HdFcBaNk")   == "HDFCBANK"
def test_ticker_num():     assert normalize_ticker("NIFTY50")    == "NIFTY50"
def test_ticker_lower():   assert normalize_ticker("reliance")   == "RELIANCE"
def test_ticker_icicib():  assert normalize_ticker("icicibank")  == "ICICIBANK"
def test_ticker_sbi():     assert normalize_ticker("sbin")       == "SBIN"
def test_ticker_ltim():    assert normalize_ticker("ltim")       == "LTIM"
def test_ticker_bpcl():    assert normalize_ticker("bpcl")       == "BPCL"
def test_ticker_ongc():    assert normalize_ticker("ongc")       == "ONGC"
def test_ticker_ntpc():    assert normalize_ticker("ntpc")       == "NTPC"

if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
