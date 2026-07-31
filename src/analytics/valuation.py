import pandas as pd
import sqlite3

BASE = r"C:\Users\Aman Karwal\nifty100_capstone\\"
DB   = BASE + "data\\db\\nifty100.db"

conn = sqlite3.connect(DB)
ratios    = pd.read_sql("""
    SELECT f.* FROM financial_ratios_computed f
    WHERE year = (SELECT MAX(year) FROM financial_ratios_computed f2
                  WHERE f2.company_id = f.company_id)
""", conn)
companies = pd.read_sql("SELECT * FROM companies", conn)
sectors   = pd.read_sql("SELECT * FROM sectors", conn)
mktcap    = pd.read_sql("""
    SELECT * FROM market_cap
    WHERE year = (SELECT MAX(year) FROM market_cap m2
                  WHERE m2.company_id = market_cap.company_id)
""", conn)
conn.close()

merged = ratios.merge(companies[["id","company_name"]], 
                       left_on="company_id", right_on="id", how="left")
merged = merged.merge(sectors[["company_id","broad_sector"]], 
                       on="company_id", how="left")
merged = merged.merge(mktcap[["company_id","market_cap_crore",
                               "pe_ratio","pb_ratio","ev_ebitda",
                               "dividend_yield_pct"]], 
                       on="company_id", how="left")

# FCF Yield
merged["fcf_yield_pct"] = (
    merged["fcf_cr"] / merged["market_cap_crore"] * 100
).round(4)

# Sector median P/E
sector_pe = merged.groupby("broad_sector")["pe_ratio"].median()
merged["sector_median_pe"] = merged["broad_sector"].map(sector_pe)

# 5yr median PE from market cap table
conn = sqlite3.connect(DB)
all_mkt = pd.read_sql("SELECT * FROM market_cap", conn)
conn.close()
pe_5yr = all_mkt.groupby("company_id")["pe_ratio"].median()
merged["pe_5yr_median"] = merged["company_id"].map(pe_5yr)

# Overvaluation flag
def flag_pe(pe, sector_med):
    if pd.isna(pe) or pd.isna(sector_med): return "N/A"
    if pe > sector_med * 1.5: return "Caution"
    if pe < sector_med * 0.7: return "Discount"
    return "Fair"

merged["pe_vs_sector_pct"] = (
    (merged["pe_ratio"] - merged["sector_median_pe"]) / 
     merged["sector_median_pe"] * 100).round(2)

merged["valuation_flag"] = merged.apply(
    lambda r: flag_pe(r["pe_ratio"], r["sector_median_pe"]), axis=1)

# Save valuation_summary.xlsx
cols = ["company_id","company_name","broad_sector",
        "pe_ratio","pb_ratio","ev_ebitda","fcf_yield_pct",
        "pe_5yr_median","pe_vs_sector_pct","valuation_flag","dividend_yield_pct"]
cols = [c for c in cols if c in merged.columns]

merged[cols].to_excel(BASE + "output\\valuation_summary.xlsx", index=False)

# Save valuation_flags.csv
flags = merged[merged["valuation_flag"].isin(["Caution","Discount"])]
flags[cols].to_csv(BASE + "output\\valuation_flags.csv", index=False)

print(f"Saved: valuation_summary.xlsx — {len(merged)} companies")
print(f"Saved: valuation_flags.csv — {len(flags)} flagged companies")
print()
print("Valuation Flag Distribution:")
print(merged["valuation_flag"].value_counts())
