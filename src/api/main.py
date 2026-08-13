from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3, time, os

app = FastAPI(title="Nifty 100 Analytics API", version="1.0.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

DB = r"C:\Users\Aman Karwal\nifty100_capstone\data\db\nifty100.db"
START_TIME = time.time()

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

from routers import companies, screener, sectors, peers, health, portfolio, documents, valuation
app.include_router(health.router,     prefix="/api/v1")
app.include_router(companies.router,  prefix="/api/v1")
app.include_router(screener.router,   prefix="/api/v1")
app.include_router(sectors.router,    prefix="/api/v1")
app.include_router(peers.router,      prefix="/api/v1")
app.include_router(portfolio.router,  prefix="/api/v1")
app.include_router(documents.router,  prefix="/api/v1")
app.include_router(valuation.router,  prefix="/api/v1")
