-- Nifty 100 — 10 Exploratory SQL Queries
-- Aman Karwal | Sprint 1 | July 2026

-- Q1: Total companies loaded
SELECT COUNT(*) as total_companies FROM companies;
-- Expected: 92

-- Q2: Year coverage per company (P&L)
SELECT company_id, COUNT(*) as years_of_data
FROM profitandloss
GROUP BY company_id
ORDER BY years_of_data DESC
LIMIT 10;

-- Q3: Companies with less than 5 years data
SELECT company_id, COUNT(*) as years
FROM profitandloss
GROUP BY company_id
HAVING COUNT(*) < 5;

-- Q4: Missing sales values
SELECT COUNT(*) as missing_sales
FROM profitandloss
WHERE sales IS NULL OR sales <= 0;

-- Q5: Sector distribution
SELECT broad_sector, COUNT(*) as companies
FROM sectors
GROUP BY broad_sector
ORDER BY companies DESC;

-- Q6: Balance sheet balance check
SELECT company_id, year,
       total_assets, total_liabilities,
       ABS(total_assets - total_liabilities) as diff
FROM balancesheet
WHERE ABS(total_assets - total_liabilities) > total_assets * 0.01
LIMIT 10;

-- Q7: Debt-free companies (latest year)
SELECT p.company_id, c.company_name, b.borrowings
FROM balancesheet b
JOIN companies c ON b.company_id = c.id
JOIN (SELECT company_id, MAX(year) as max_year
      FROM balancesheet GROUP BY company_id) p
ON b.company_id = p.company_id AND b.year = p.max_year
WHERE b.borrowings = 0 OR b.borrowings IS NULL
ORDER BY b.company_id;

-- Q8: Top 10 companies by revenue (latest year)
SELECT p.company_id, c.company_name, p.sales
FROM profitandloss p
JOIN companies c ON p.company_id = c.id
JOIN (SELECT company_id, MAX(year) as max_year
      FROM profitandloss GROUP BY company_id) latest
ON p.company_id = latest.company_id AND p.year = latest.max_year
ORDER BY p.sales DESC
LIMIT 10;

-- Q9: Cash flow sign distribution
SELECT
    CASE WHEN operating_activity > 0 THEN 'Positive CFO'
         ELSE 'Negative CFO' END as cfo_status,
    COUNT(*) as companies
FROM cashflow
WHERE year = (SELECT MAX(year) FROM cashflow)
GROUP BY cfo_status;

-- Q10: Stock price date coverage
SELECT company_id,
       MIN(date) as first_date,
       MAX(date) as last_date,
       COUNT(*) as months
FROM stock_prices
GROUP BY company_id
ORDER BY months DESC
LIMIT 5;
