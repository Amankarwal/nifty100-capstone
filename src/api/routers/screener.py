from fastapi import APIRouter, Query, HTTPException
import sqlite3
from typing import Optional

router = APIRouter()
DB = r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db"

@router.get("/screener")
def screener(
    min_roe: Optional[float]=None,
    max_de:  Optional[float]=None,
    sector:  Optional[str]=None,
    min_rev_cagr_5yr: Optional[float]=None,
    min_pat_cagr_5yr: Optional[float]=None,
    max_pe:  Optional[float]=None,
):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    
    query = """
        SELECT r.company_id, c.company_name, s.broad_sector,
               r.roe, r.de_ratio, r.npm, r.revenue_cagr_5yr,
               r.pat_cagr_5yr, r.fcf_cr
        FROM financial_ratios_computed r
        JOIN companies c ON r.company_id = c.id
        LEFT JOIN sectors s ON r.company_id = s.company_id
        WHERE r.year = (SELECT MAX(year) FROM financial_ratios_computed r2
                        WHERE r2.company_id = r.company_id)
    """
    params = []
    if min_roe is not None:
        query += " AND r.roe >= ?"
        params.append(min_roe)
    if max_de is not None:
        query += " AND r.de_ratio <= ?"
        params.append(max_de)
    if sector:
        query += " AND s.broad_sector = ?"
        params.append(sector)
    if min_rev_cagr_5yr is not None:
        query += " AND r.revenue_cagr_5yr >= ?"
        params.append(min_rev_cagr_5yr)
    if min_pat_cagr_5yr is not None:
        query += " AND r.pat_cagr_5yr >= ?"
        params.append(min_pat_cagr_5yr)
    
    query += " ORDER BY r.roe DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]
