from fastapi import APIRouter
import sqlite3

router = APIRouter()
DB = r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db"

@router.get("/market-cap/{ticker}")
def get_market_cap(ticker: str):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM market_cap WHERE company_id=? ORDER BY year",
        [ticker.upper()]).fetchall()
    conn.close()
    return [dict(r) for r in rows]
