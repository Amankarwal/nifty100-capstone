from fastapi import APIRouter, HTTPException
import sqlite3

router = APIRouter()
DB = r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db"

@router.get("/peers/{group_name}")
def get_peers(group_name: str):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT p.company_id, p.is_benchmark, c.company_name,
               r.roe, r.roce, r.npm, r.de_ratio, r.revenue_cagr_5yr
        FROM peer_groups p
        JOIN companies c ON p.company_id = c.id
        LEFT JOIN financial_ratios_computed r ON p.company_id = r.company_id
          AND r.year = (SELECT MAX(year) FROM financial_ratios_computed r2
                        WHERE r2.company_id = r.company_id)
        WHERE p.peer_group_name = ?
    """, [group_name]).fetchall()
    conn.close()
    if not rows:
        raise HTTPException(status_code=404, detail="Peer group not found")
    return [dict(r) for r in rows]
