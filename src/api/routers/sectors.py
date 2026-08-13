from fastapi import APIRouter, HTTPException
import sqlite3

router = APIRouter()
DB = r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db"

@router.get("/sectors")
def list_sectors():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT s.broad_sector,
               COUNT(DISTINCT s.company_id) as company_count,
               ROUND(AVG(r.roe), 2) as median_roe,
               ROUND(AVG(r.de_ratio), 2) as median_de
        FROM sectors s
        LEFT JOIN financial_ratios_computed r ON s.company_id = r.company_id
          AND r.year = (SELECT MAX(year) FROM financial_ratios_computed r2
                        WHERE r2.company_id = r.company_id)
        GROUP BY s.broad_sector
        ORDER BY company_count DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/sectors/{sector}/companies")
def sector_companies(sector: str):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT c.id, c.company_name, s.sub_sector,
               r.roe, r.roce, r.npm, r.de_ratio, r.revenue_cagr_5yr
        FROM sectors s
        JOIN companies c ON s.company_id = c.id
        LEFT JOIN financial_ratios_computed r ON s.company_id = r.company_id
          AND r.year = (SELECT MAX(year) FROM financial_ratios_computed r2
                        WHERE r2.company_id = r.company_id)
        WHERE s.broad_sector = ?
        ORDER BY r.roe DESC
    """, [sector]).fetchall()
    conn.close()
    if not rows:
        raise HTTPException(status_code=404, detail="Sector not found")
    return [dict(r) for r in rows]
