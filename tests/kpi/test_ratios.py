import pytest
import pandas as pd

def compute_npm(net_profit, sales):
    if pd.isna(sales) or sales == 0: return None
    return round(net_profit / sales * 100, 4)

def compute_roe(net_profit, equity_capital, reserves):
    equity = (equity_capital or 0) + (reserves or 0)
    if pd.isna(equity) or equity <= 0: return None
    roe = net_profit / equity * 100
    if abs(roe) > 500: return None
    return round(roe, 4)

def compute_de(borrowings, equity_capital, reserves):
    equity = (equity_capital or 0) + (reserves or 0)
    if pd.isna(equity) or equity <= 0: return None
    if pd.isna(borrowings) or borrowings == 0: return 0.0
    return round(borrowings / equity, 4)

def compute_icr(operating_profit, other_income, interest):
    if pd.isna(interest) or interest == 0: return None
    return round((operating_profit + (other_income or 0)) / interest, 4)

def compute_cagr(series, n_years):
    series = pd.Series(series).dropna().reset_index(drop=True)
    if len(series) < n_years + 1: return None, "INSUFFICIENT"
    start, end = series.iloc[-(n_years+1)], series.iloc[-1]
    if start == 0: return None, "ZERO_BASE"
    if start < 0 and end > 0: return None, "TURNAROUND"
    if start < 0 and end < 0: return None, "BOTH_NEGATIVE"
    if start > 0 and end < 0: return None, "DECLINE_TO_LOSS"
    return round(((end/start)**(1/n_years)-1)*100, 4), "OK"

def compute_fcf(cfo, cfi):
    return (cfo or 0) + (cfi or 0)

def compute_roa(net_profit, total_assets):
    if pd.isna(total_assets) or total_assets == 0: return None
    return round(net_profit / total_assets * 100, 4)

def test_npm_normal():      assert compute_npm(100, 500) == 20.0
def test_npm_zero_sales():  assert compute_npm(100, 0)   is None
def test_npm_negative():    assert compute_npm(-50, 500) == -10.0

def test_roe_normal():      assert compute_roe(100, 10, 490) == 20.0
def test_roe_neg_equity():  assert compute_roe(100, -10, 5)  is None
def test_roe_zero_equity(): assert compute_roe(100, 0, 0)    is None

def test_roa_normal():      assert compute_roa(100, 1000) == 10.0
def test_roa_zero_assets(): assert compute_roa(100, 0)    is None

def test_de_debtfree():     assert compute_de(0,   100, 400) == 0.0
def test_de_normal():       assert compute_de(200, 100, 400) == 0.4
def test_de_neg_equity():   assert compute_de(200, -100, 50) is None

def test_icr_normal():      assert compute_icr(100, 10, 20) == 5.5
def test_icr_debtfree():    assert compute_icr(100, 10, 0)  is None
def test_icr_label():
    result = compute_icr(100, 10, 0)
    label = "Debt Free" if result is None else ""
    assert label == "Debt Free"

def test_cagr_normal():
    val, flag = compute_cagr([100,110,121,133,146,161], 5)
    assert abs(val - 10.0) < 0.1 and flag == "OK"

def test_cagr_turnaround():
    val, flag = compute_cagr([-100,-50,10,20,30,50], 5)
    assert val is None and flag == "TURNAROUND"

def test_cagr_decline():
    val, flag = compute_cagr([100,110,120,100,50,-10], 5)
    assert val is None and flag == "DECLINE_TO_LOSS"

def test_cagr_both_neg():
    val, flag = compute_cagr([-100,-90,-80,-70,-60,-50], 5)
    assert val is None and flag == "BOTH_NEGATIVE"

def test_cagr_zero_base():
    val, flag = compute_cagr([0,10,20,30,40,50], 5)
    assert val is None and flag == "ZERO_BASE"

def test_cagr_insufficient():
    val, flag = compute_cagr([100,110], 5)
    assert val is None and flag == "INSUFFICIENT"

def test_fcf_positive():    assert compute_fcf(100, -80) == 20
def test_fcf_negative():    assert compute_fcf(50, -100) == -50
