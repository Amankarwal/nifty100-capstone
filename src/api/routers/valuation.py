from fastapi import APIRouter
import pandas as pd

router = APIRouter()
BASE = r"C:\Users\Aman Karwal\nifty100_capstone\\"

@router.get("/valuation/summary")
def valuation_summary():
    try:
        df = pd.read_excel(BASE + "output\\valuation_summary.xlsx")
        return df.to_dict(orient="records")
    except:
        return {"error": "Valuation summary not found"}
