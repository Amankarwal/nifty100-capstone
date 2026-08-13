from fastapi import APIRouter
import sqlite3, time

router = APIRouter()
DB = r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db"
START = time.time()

@router.get("/health")
def health_check():
    conn = sqlite3.connect(DB)
    tables = ["companies","profitandloss","balancesheet","cashflow",
              "sectors","stock_prices","market_cap",
              "financial_ratios_computed","peer_groups","prosandcons"]
    counts = {}
    for t in tables:
        try:
            counts[t] = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        except:
            counts[t] = 0
    conn.close()
    return {"status":"ok", "db_row_counts":counts,
            "uptime_seconds":round(time.time()-START,1), "version":"1.0.0"}
