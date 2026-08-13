from fastapi import APIRouter
import sqlite3

router = APIRouter()
DB = r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db"

@router.get("/portfolio/stats")
def portfolio_stats():
    import pandas as pd
    conn = sqlite3.connect(DB)
    df = pd.read_sql("""
        SELECT roe, roce, npm, de_ratio, revenue_cagr_5yr,
               pat_cagr_5yr, fcf_cr, asset_turnover, icr, roa
        FROM financial_ratios_computed
        WHERE year = (SELECT MAX(year) FROM financial_ratios_computed f2
                      WHERE f2.company_id = financial_ratios_computed.company_id)
    """, conn)
    conn.close()
    result = {}
    for col in df.columns:
        s = df[col].dropna()
        result[col] = {
            "P10": round(s.quantile(0.10), 4),
            "P25": round(s.quantile(0.25), 4),
            "P50": round(s.quantile(0.50), 4),
            "P75": round(s.quantile(0.75), 4),
            "P90": round(s.quantile(0.90), 4),
            "mean": round(s.mean(), 4),
            "std":  round(s.std(), 4),
        }
    return result
