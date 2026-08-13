from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
import sqlite3, os
from typing import Optional

router = APIRouter()
DB = r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db"
BASE = r"C:\Users\Aman Karwal\nifty100_capstone\\"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

@router.get("/companies")
def list_companies(sector: Optional[str]=None, search: Optional[str]=None):
    conn = get_db()
    query = """
        SELECT c.id, c.company_name, s.broad_sector, s.sub_sector,
               r.roe as roe_pct, r.roce as roce_pct
        FROM companies c
        LEFT JOIN sectors s ON c.id = s.company_id
        LEFT JOIN financial_ratios_computed r ON c.id = r.company_id
          AND r.year = (SELECT MAX(year) FROM financial_ratios_computed r2
                        WHERE r2.company_id = c.id)
    """
    params = []
    wheres = []
    if sector:
        wheres.append("s.broad_sector = ?")
        params.append(sector)
    if search:
        wheres.append("(c.id LIKE ? OR c.company_name LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%"])
    if wheres:
        query += " WHERE " + " AND ".join(wheres)
    
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/companies/{ticker}")
def get_company(ticker: str):
    conn = get_db()
    comp = conn.execute(
        "SELECT * FROM companies WHERE id = ?", [ticker.upper()]).fetchone()
    if not comp:
        raise HTTPException(status_code=404, detail="Ticker not found")
    
    sec = conn.execute(
        "SELECT * FROM sectors WHERE company_id = ?", [ticker.upper()]).fetchone()
    rat = conn.execute("""
        SELECT * FROM financial_ratios_computed WHERE company_id = ?
        AND year = (SELECT MAX(year) FROM financial_ratios_computed WHERE company_id = ?)
    """, [ticker.upper(), ticker.upper()]).fetchone()
    conn.close()
    
    result = dict(comp)
    if sec: result.update(dict(sec))
    if rat: result.update(dict(rat))
    return result

@router.get("/companies/{ticker}/pl")
def get_pl(ticker: str, from_year: Optional[str]=None, to_year: Optional[str]=None):
    conn = get_db()
    comp = conn.execute("SELECT id FROM companies WHERE id=?", [ticker.upper()]).fetchone()
    if not comp:
        raise HTTPException(status_code=404, detail="Ticker not found")
    query = "SELECT * FROM profitandloss WHERE company_id=? ORDER BY year"
    params = [ticker.upper()]
    if from_year:
        query += " AND year >= ?"
        params.append(from_year)
    if to_year:
        query += " AND year <= ?"
        params.append(to_year)
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/companies/{ticker}/bs")
def get_bs(ticker: str):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM balancesheet WHERE company_id=? ORDER BY year",
        [ticker.upper()]).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/companies/{ticker}/cashflow")
def get_cashflow(ticker: str):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM cashflow WHERE company_id=? ORDER BY year",
        [ticker.upper()]).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/companies/{ticker}/ratios")
def get_ratios(ticker: str, year: Optional[str]=None):
    conn = get_db()
    if year:
        rows = conn.execute(
            "SELECT * FROM financial_ratios_computed WHERE company_id=? AND year=?",
            [ticker.upper(), year]).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM financial_ratios_computed WHERE company_id=? ORDER BY year",
            [ticker.upper()]).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/companies/{ticker}/tearsheet")
def get_tearsheet(ticker: str):
    path = BASE + f"reports\\tearsheets\\{ticker.upper()}_tearsheet.pdf"
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Tearsheet not found")
    return FileResponse(path, media_type="application/pdf",
                        filename=f"{ticker}_tearsheet.pdf")

@router.get("/companies/{ticker}/documents")
def get_documents(ticker: str):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM documents WHERE company_id=? ORDER BY Year DESC",
        [ticker.upper()]).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/companies/{ticker}/peers/compare")
def compare_peers(ticker: str):
    conn = get_db()
    peer_group = conn.execute(
        "SELECT peer_group_name FROM peer_groups WHERE company_id=?",
        [ticker.upper()]).fetchone()
    if not peer_group:
        return {"message": "No peer group found", "company_id": ticker}
    
    group_name = peer_group[0]
    members = conn.execute(
        "SELECT company_id FROM peer_groups WHERE peer_group_name=?",
        [group_name]).fetchall()
    member_ids = [m[0] for m in members]
    
    metrics = ["roe","roce","npm","de_ratio","revenue_cagr_5yr",
               "pat_cagr_5yr","fcf_cr","asset_turnover"]
    
    result = {"ticker": ticker, "peer_group": group_name, "metrics": {}}
    for m in metrics:
        try:
            comp_val = conn.execute(
                f"SELECT {m} FROM financial_ratios_computed WHERE company_id=? "
                f"ORDER BY year DESC LIMIT 1", [ticker.upper()]).fetchone()
            avg_val = conn.execute(
                f"SELECT AVG({m}) FROM financial_ratios_computed WHERE company_id IN ({','.join(['?']*len(member_ids))})",
                member_ids).fetchone()
            result["metrics"][m] = {
                "company": comp_val[0] if comp_val else None,
                "peer_avg": avg_val[0] if avg_val else None
            }
        except:
            pass
    conn.close()
    return result
