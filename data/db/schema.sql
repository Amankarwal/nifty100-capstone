-- Nifty 100 Financial Intelligence Platform
-- Schema v1.0 | Aman Karwal | July 2026
-- PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS companies (
    id              TEXT PRIMARY KEY,
    company_name    TEXT NOT NULL,
    about_company   TEXT,
    website         TEXT,
    face_value      REAL,
    book_value      REAL,
    roce_percentage REAL,
    roe_percentage  REAL
);

CREATE TABLE IF NOT EXISTS profitandloss (
    company_id          TEXT NOT NULL REFERENCES companies(id),
    year                TEXT NOT NULL,
    sales               REAL,
    expenses            REAL,
    operating_profit    REAL,
    opm_percentage      REAL,
    other_income        REAL,
    interest            REAL,
    depreciation        REAL,
    profit_before_tax   REAL,
    tax_percentage      REAL,
    net_profit          REAL,
    eps                 REAL,
    dividend_payout     REAL,
    PRIMARY KEY (company_id, year)
);

CREATE TABLE IF NOT EXISTS balancesheet (
    company_id          TEXT NOT NULL REFERENCES companies(id),
    year                TEXT NOT NULL,
    equity_capital      REAL,
    reserves            REAL,
    borrowings          REAL,
    other_liabilities   REAL,
    total_liabilities   REAL,
    fixed_assets        REAL,
    cwip                REAL,
    investments         REAL,
    other_asset         REAL,
    total_assets        REAL,
    PRIMARY KEY (company_id, year)
);

CREATE TABLE IF NOT EXISTS cashflow (
    company_id          TEXT NOT NULL REFERENCES companies(id),
    year                TEXT NOT NULL,
    operating_activity  REAL,
    investing_activity  REAL,
    financing_activity  REAL,
    net_cash_flow       REAL,
    PRIMARY KEY (company_id, year)
);

CREATE TABLE IF NOT EXISTS sectors (
    company_id          TEXT PRIMARY KEY REFERENCES companies(id),
    broad_sector        TEXT,
    sub_sector          TEXT,
    index_weight_pct    REAL,
    market_cap_category TEXT
);

CREATE TABLE IF NOT EXISTS stock_prices (
    company_id      TEXT NOT NULL REFERENCES companies(id),
    date            TEXT NOT NULL,
    open_price      REAL,
    high_price      REAL,
    low_price       REAL,
    close_price     REAL,
    volume          INTEGER,
    adjusted_close  REAL,
    PRIMARY KEY (company_id, date)
);

CREATE TABLE IF NOT EXISTS market_cap (
    company_id              TEXT NOT NULL REFERENCES companies(id),
    year                    INTEGER NOT NULL,
    market_cap_crore        REAL,
    enterprise_value_crore  REAL,
    pe_ratio                REAL,
    pb_ratio                REAL,
    ev_ebitda               REAL,
    dividend_yield_pct      REAL,
    PRIMARY KEY (company_id, year)
);

CREATE TABLE IF NOT EXISTS financial_ratios (
    company_id  TEXT NOT NULL REFERENCES companies(id),
    year        TEXT NOT NULL,
    net_profit_margin_pct       REAL,
    operating_profit_margin_pct REAL,
    return_on_equity_pct        REAL,
    debt_to_equity              REAL,
    interest_coverage           REAL,
    asset_turnover              REAL,
    free_cash_flow_cr           REAL,
    capex_cr                    REAL,
    earnings_per_share          REAL,
    book_value_per_share        REAL,
    dividend_payout_ratio_pct   REAL,
    total_debt_cr               REAL,
    cash_from_operations_cr     REAL,
    PRIMARY KEY (company_id, year)
);

CREATE TABLE IF NOT EXISTS peer_groups (
    company_id      TEXT NOT NULL REFERENCES companies(id),
    peer_group_name TEXT NOT NULL,
    is_benchmark    INTEGER DEFAULT 0
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_pl_company  ON profitandloss(company_id);
CREATE INDEX IF NOT EXISTS idx_pl_year     ON profitandloss(year);
CREATE INDEX IF NOT EXISTS idx_bs_company  ON balancesheet(company_id);
CREATE INDEX IF NOT EXISTS idx_cf_company  ON cashflow(company_id);
CREATE INDEX IF NOT EXISTS idx_sp_company  ON stock_prices(company_id);
CREATE INDEX IF NOT EXISTS idx_mc_company  ON market_cap(company_id);
