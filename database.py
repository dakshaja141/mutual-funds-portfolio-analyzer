"""
Centralized SQLite Database Manager for Mutual Fund Fact Sheets.
Conforms to VIT FF No. 180 standardized schema.
Supports interactive editing, deduplication, and export.
"""

import sqlite3
import pandas as pd
from typing import List, Dict, Any, Optional

DB_PATH = "mf_data.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS portfolio_export (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amc_name TEXT NOT NULL,
            amc_code TEXT,
            scheme_name TEXT NOT NULL,
            scheme_code_isin TEXT,
            portfolio_date TEXT NOT NULL,
            asset_class TEXT DEFAULT 'Equity',
            company_name TEXT NOT NULL,
            isin TEXT DEFAULT 'UNKNOWN',
            industry_sector_rating TEXT,
            quantity REAL DEFAULT 0.0,
            market_value_lakhs REAL DEFAULT 0.0,
            pct_to_nav REAL DEFAULT 0.0,
            coupon_pct REAL,
            ytm_pct REAL,
            maturity_date TEXT,
            source_file TEXT
        )
    """)
    c.execute("CREATE INDEX IF NOT EXISTS idx_scheme_date ON portfolio_export(scheme_name, portfolio_date)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_amc ON portfolio_export(amc_name)")
    conn.commit()
    conn.close()

def save_extracted_portfolio(data: dict, source_file: str):
    conn = get_connection()
    c = conn.cursor()
    
    amc_name = (data.get("amc_name") or "Mutual Fund AMC").strip()
    amc_code = (data.get("amc_code") or "").strip()
    scheme_name = (data.get("scheme_name") or "Mutual Fund Scheme").strip()
    scheme_code_isin = (data.get("scheme_code_isin") or "").strip()
    portfolio_date = (data.get("portfolio_date") or "31-08-2026").strip()
    
    # Avoid duplicate re-insertions if same scheme and date already exist
    c.execute("""
        DELETE FROM portfolio_export 
        WHERE scheme_name = ? AND portfolio_date = ?
    """, (scheme_name, portfolio_date))
    
    for h in data.get("holdings", []):
        if not h:
            continue
        c.execute("""
            INSERT INTO portfolio_export 
            (amc_name, amc_code, scheme_name, scheme_code_isin, portfolio_date, asset_class, 
             company_name, isin, industry_sector_rating, quantity, market_value_lakhs, 
             pct_to_nav, coupon_pct, ytm_pct, maturity_date, source_file)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            amc_name, amc_code, scheme_name, scheme_code_isin, portfolio_date,
            h.get("asset_class") or "Equity",
            (h.get("company_name") or "").strip(),
            (h.get("isin") or "UNKNOWN").strip().upper(),
            (h.get("industry_sector_rating") or "").strip(),
            float(h.get("quantity") or 0.0),
            float(h.get("market_value_lakhs") or 0.0),
            float(h.get("pct_to_nav") or 0.0),
            float(h.get("coupon_pct")) if h.get("coupon_pct") is not None else None,
            float(h.get("ytm_pct")) if h.get("ytm_pct") is not None else None,
            h.get("maturity_date"),
            source_file
        ))
        
    conn.commit()
    conn.close()

def save_edited_portfolio(scheme_name: str, portfolio_date: str, edited_df: pd.DataFrame):
    """Saves user-edited holdings DataFrame back into the database."""
    conn = get_connection()
    c = conn.cursor()

    # Get amc info from existing rows
    c.execute("SELECT amc_name, amc_code, scheme_code_isin, source_file FROM portfolio_export WHERE scheme_name = ? AND portfolio_date = ? LIMIT 1", (scheme_name, portfolio_date))
    row = c.fetchone()
    amc_name = row[0] if row else "Mutual Fund AMC"
    amc_code = row[1] if row else ""
    scheme_code_isin = row[2] if row else ""
    source_file = row[3] if row else "Manual_Edit.csv"

    # Delete existing
    c.execute("DELETE FROM portfolio_export WHERE scheme_name = ? AND portfolio_date = ?", (scheme_name, portfolio_date))

    for _, h in edited_df.iterrows():
        c.execute("""
            INSERT INTO portfolio_export 
            (amc_name, amc_code, scheme_name, scheme_code_isin, portfolio_date, asset_class, 
             company_name, isin, industry_sector_rating, quantity, market_value_lakhs, 
             pct_to_nav, coupon_pct, ytm_pct, maturity_date, source_file)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            amc_name, amc_code, scheme_name, scheme_code_isin, portfolio_date,
            h.get("asset_class", "Equity"),
            str(h.get("company_name", "")).strip(),
            str(h.get("isin", "UNKNOWN")).strip().upper(),
            str(h.get("sector", h.get("industry_sector_rating", ""))).strip(),
            float(h.get("quantity", 0.0) or 0.0),
            float(h.get("market_value_lakhs", 0.0) or 0.0),
            float(h.get("pct_to_nav", 0.0) or 0.0),
            float(h.get("coupon_pct")) if pd.notna(h.get("coupon_pct")) else None,
            float(h.get("ytm_pct")) if pd.notna(h.get("ytm_pct")) else None,
            str(h.get("maturity_date", "")) if pd.notna(h.get("maturity_date")) else None,
            source_file
        ))

    conn.commit()
    conn.close()

def load_all_portfolio_data() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM portfolio_export ORDER BY amc_name, scheme_name, portfolio_date, pct_to_nav DESC", conn)
    conn.close()
    return df

def get_unique_amcs() -> List[str]:
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT DISTINCT amc_name FROM portfolio_export WHERE amc_name IS NOT NULL AND amc_name != '' ORDER BY amc_name")
    rows = [r[0] for r in c.fetchall()]
    conn.close()
    return rows

def get_schemes(amc_name: Optional[str] = None) -> List[str]:
    conn = get_connection()
    c = conn.cursor()
    if amc_name:
        c.execute("SELECT DISTINCT scheme_name FROM portfolio_export WHERE amc_name = ? ORDER BY scheme_name", (amc_name,))
    else:
        c.execute("SELECT DISTINCT scheme_name FROM portfolio_export ORDER BY scheme_name")
    rows = [r[0] for r in c.fetchall()]
    conn.close()
    return rows

def get_reporting_periods(scheme_name: str) -> List[str]:
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT DISTINCT portfolio_date FROM portfolio_export WHERE scheme_name = ? ORDER BY portfolio_date DESC", (scheme_name,))
    rows = [r[0] for r in c.fetchall()]
    conn.close()
    return rows

def get_portfolio_holdings(scheme_name: str, portfolio_date: str) -> pd.DataFrame:
    conn = get_connection()
    query = """
        SELECT id, asset_class, company_name, isin, industry_sector_rating as sector,
               quantity, market_value_lakhs, pct_to_nav, coupon_pct, ytm_pct, maturity_date
        FROM portfolio_export
        WHERE scheme_name = ? AND portfolio_date = ?
        ORDER BY pct_to_nav DESC
    """
    df = pd.read_sql_query(query, conn, params=(scheme_name, portfolio_date))
    conn.close()
    return df

def delete_scheme(scheme_name: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM portfolio_export WHERE scheme_name = ?", (scheme_name,))
    conn.commit()
    conn.close()

def clear_all_data():
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM portfolio_export")
    conn.commit()
    conn.close()
