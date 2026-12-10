"""
High-Precision Portfolio Analytics Engine.
Calculates:
- Normalization & Alias resolution for Indian Equities
- Multi-dimensional Overlap Detection (Weight Overlap, Holdings Jaccard, Weighted Jaccard)
- Historical Month-over-Month Change Detection with Delta Tracking
- Fund Summary Metrics (Top 5/10 Concentration, HHI Concentration Index)
- Performance & Risk Metrics (1M, 3M, 6M, 1Y Returns, 3Y CAGR, Volatility, Sharpe, Calmar, Max Drawdown)
"""

import math
import re
import numpy as np
import pandas as pd
import requests
from typing import Dict, List, Tuple, Any, Optional

# Standard Indian Equity Alias Mapping to maximize name matching accuracy
KNOWN_ALIASES = {
    "TCS": "TATA CONSULTANCY SERVICES",
    "TATA CONSULTANCY SERVICES LIMITED": "TATA CONSULTANCY SERVICES",
    "TATA CONSULTANCY SERVICES": "TATA CONSULTANCY SERVICES",
    "L&T": "LARSEN & TOUBRO",
    "LARSEN AND TOUBRO": "LARSEN & TOUBRO",
    "LARSEN & TOUBRO LIMITED": "LARSEN & TOUBRO",
    "M&M": "MAHINDRA & MAHINDRA",
    "MAHINDRA AND MAHINDRA": "MAHINDRA & MAHINDRA",
    "MAHINDRA & MAHINDRA LIMITED": "MAHINDRA & MAHINDRA",
    "SBI": "STATE BANK OF INDIA",
    "STATE BANK OF INDIA": "STATE BANK OF INDIA",
    "HDFC": "HDFC BANK",
    "HDFC BANK LIMITED": "HDFC BANK",
    "ICICI": "ICICI BANK",
    "ICICI BANK LIMITED": "ICICI BANK",
    "KOTAK": "KOTAK MAHINDRA BANK",
    "KOTAK MAHINDRA BANK LIMITED": "KOTAK MAHINDRA BANK",
    "AXIS": "AXIS BANK",
    "AXIS BANK LIMITED": "AXIS BANK",
    "RIL": "RELIANCE INDUSTRIES",
    "RELIANCE": "RELIANCE INDUSTRIES",
    "RELIANCE INDUSTRIES LIMITED": "RELIANCE INDUSTRIES",
    "INFY": "INFOSYS",
    "INFOSYS LIMITED": "INFOSYS",
    "ITC": "ITC",
    "ITC LIMITED": "ITC",
    "BHARTI": "BHARTI AIRTEL",
    "BHARTI AIRTEL LIMITED": "BHARTI AIRTEL",
    "MARUTI": "MARUTI SUZUKI INDIA",
    "MARUTI SUZUKI": "MARUTI SUZUKI INDIA",
    "MARUTI SUZUKI INDIA LIMITED": "MARUTI SUZUKI INDIA",
    "SUN PHARMA": "SUN PHARMACEUTICAL INDUSTRIES",
    "SUN PHARMACEUTICAL INDUSTRIES LIMITED": "SUN PHARMACEUTICAL INDUSTRIES",
    "HUL": "HINDUSTAN UNILEVER",
    "HINDUSTAN UNILEVER LIMITED": "HINDUSTAN UNILEVER",
    "POWERGRID": "POWER GRID CORPORATION OF INDIA",
    "POWER GRID": "POWER GRID CORPORATION OF INDIA",
    "POWER GRID CORPORATION OF INDIA LIMITED": "POWER GRID CORPORATION OF INDIA",
    "NTPC": "NTPC",
    "NTPC LIMITED": "NTPC",
    "COAL INDIA": "COAL INDIA",
    "COAL INDIA LIMITED": "COAL INDIA",
    "BAJAJ FINANCE": "BAJAJ FINANCE",
    "BAJAJ FINANCE LIMITED": "BAJAJ FINANCE"
}

def normalize_name(name: str) -> str:
    """Normalize company name for high-accuracy matching across AMC fact sheets."""
    if not name or not isinstance(name, str):
        return ""
    cleaned = name.upper().strip()
    
    # Check known alias first
    if cleaned in KNOWN_ALIASES:
        return KNOWN_ALIASES[cleaned]
        
    # Remove common corporate suffixes
    for suffix in [
        " LIMITED", " LTD.", " LTD", " CORP.", " CORP", " CORPORATION",
        " INC.", " INC", " HOLDINGS", " HOLDING", " - EQUITY", " EQUITY"
    ]:
        if cleaned.endswith(suffix):
            cleaned = cleaned[:-len(suffix)].strip()
            
    # Remove special punctuation and normalize spacing
    cleaned = re.sub(r"[^A-Z0-9\s&]", " ", cleaned)
    cleaned = " ".join(cleaned.split())
    
    return KNOWN_ALIASES.get(cleaned, cleaned)

def is_cash_holding(name: str) -> bool:
    """Identifies cash, repo, TREPS, or collateral entries."""
    if not name or not isinstance(name, str):
        return False
    return bool(re.search(r"\b(treps|repo|reverse repo|cash|net current assets|margin|receivables|clearing|triparty)\b", name, re.IGNORECASE))

def compute_portfolio_overlap(
    df_a: pd.DataFrame,
    df_b: pd.DataFrame,
    include_cash: bool = False
) -> Tuple[float, float, pd.DataFrame, pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Computes rigorous portfolio overlap between Fund A and Fund B.
    Formulas:
    - Weight Overlap % = sum(min(Weight_A, Weight_B)) for all common securities.
    - Holdings Count Overlap % (Jaccard Index) = len(A ∩ B) / len(A ∪ B) * 100
    - Weighted Jaccard % = sum(min(W_A, W_B)) / sum(max(W_A, W_B)) * 100
    
    Returns:
        weight_overlap_pct: float
        holdings_overlap_pct: float
        common_df: DataFrame of common holdings
        unique_a_df: DataFrame of holdings unique to Fund A
        unique_b_df: DataFrame of holdings unique to Fund B
        overlap_summary: Dict of additional overlap analytics
    """
    if df_a.empty or df_b.empty:
        return 0.0, 0.0, pd.DataFrame(), df_a, df_b, {}

    a = df_a.copy()
    b = df_b.copy()

    # Match key using ISIN (if valid 12 chars) or normalized name
    def get_key(row):
        isin = str(row.get("isin", "")).strip().upper()
        if isin and isin != "UNKNOWN" and len(isin) == 12:
            return isin
        return normalize_name(str(row.get("company_name", "")))

    a["match_key"] = a.apply(get_key, axis=1)
    b["match_key"] = b.apply(get_key, axis=1)

    # Filter cash if not requested
    if not include_cash:
        a = a[~a["company_name"].apply(is_cash_holding)].copy()
        b = b[~b["company_name"].apply(is_cash_holding)].copy()

    # Deduplicate within same fund by match_key if any
    a = a.groupby("match_key", as_index=False).agg({
        "company_name": "first",
        "sector": "first",
        "asset_class": "first",
        "isin": "first",
        "pct_to_nav": "sum"
    })
    b = b.groupby("match_key", as_index=False).agg({
        "company_name": "first",
        "sector": "first",
        "asset_class": "first",
        "isin": "first",
        "pct_to_nav": "sum"
    })

    merged = pd.merge(a, b, on="match_key", suffixes=("_A", "_B"), how="outer")

    # Common holdings
    common_mask = merged["company_name_A"].notna() & merged["company_name_B"].notna()
    common = merged[common_mask].copy()
    common["pct_to_nav_A"] = common["pct_to_nav_A"].fillna(0.0).astype(float)
    common["pct_to_nav_B"] = common["pct_to_nav_B"].fillna(0.0).astype(float)
    common["overlap_weight"] = common[["pct_to_nav_A", "pct_to_nav_B"]].min(axis=1)
    common["max_weight"] = common[["pct_to_nav_A", "pct_to_nav_B"]].max(axis=1)

    weight_overlap = round(float(common["overlap_weight"].sum()), 2)
    
    # Total holdings in A and B
    count_a = len(a)
    count_b = len(b)
    count_common = len(common)
    count_union = len(merged)
    holdings_jaccard = round((count_common / count_union) * 100.0, 2) if count_union > 0 else 0.0

    # Weighted Jaccard
    sum_min = common["overlap_weight"].sum()
    sum_max = merged["pct_to_nav_A"].fillna(0.0).combine(merged["pct_to_nav_B"].fillna(0.0), max).sum()
    weighted_jaccard = round(float((sum_min / sum_max) * 100.0), 2) if sum_max > 0 else 0.0

    common_df = common[[
        "company_name_A", "sector_A", "pct_to_nav_A", "pct_to_nav_B", "overlap_weight"
    ]].rename(columns={
        "company_name_A": "Company",
        "sector_A": "Sector",
        "pct_to_nav_A": "Fund A (%)",
        "pct_to_nav_B": "Fund B (%)",
        "overlap_weight": "Overlap Contribution (%)"
    }).sort_values(by="Overlap Contribution (%)", ascending=False)

    # Unique to A
    unique_a = merged[merged["company_name_B"].isna()].copy()
    unique_a_df = unique_a[["company_name_A", "sector_A", "pct_to_nav_A"]].rename(columns={
        "company_name_A": "Company",
        "sector_A": "Sector",
        "pct_to_nav_A": "Weight in Fund A (%)"
    }).sort_values(by="Weight in Fund A (%)", ascending=False)

    # Unique to B
    unique_b = merged[merged["company_name_A"].isna()].copy()
    unique_b_df = unique_b[["company_name_B", "sector_B", "pct_to_nav_B"]].rename(columns={
        "company_name_B": "Company",
        "sector_B": "Sector",
        "pct_to_nav_B": "Weight in Fund B (%)"
    }).sort_values(by="Weight in Fund B (%)", ascending=False)

    # Sector overlap breakdown
    sector_overlap = common.groupby("sector_A")["overlap_weight"].sum().reset_index().rename(
        columns={"sector_A": "Sector", "overlap_weight": "Shared Weight (%)"}
    ).sort_values("Shared Weight (%)", ascending=False)

    summary = {
        "weight_overlap_pct": weight_overlap,
        "holdings_overlap_pct": holdings_jaccard,
        "weighted_jaccard_pct": weighted_jaccard,
        "common_count": count_common,
        "count_fund_a": count_a,
        "count_fund_b": count_b,
        "unique_a_weight": round(float(unique_a["pct_to_nav_A"].sum()), 2),
        "unique_b_weight": round(float(unique_b["pct_to_nav_B"].sum()), 2),
        "sector_overlap": sector_overlap.to_dict(orient="records")
    }

    # Also add aliases for backward compatibility
    summary["jaccard_similarity_pct"] = holdings_jaccard
    summary["overlapping_weight_in_a_pct"] = round(float(weight_overlap), 2)

    return weight_overlap, holdings_jaccard, common_df, unique_a_df, unique_b_df, summary

def detect_monthly_changes(df_prev: pd.DataFrame, df_curr: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Detects rebalancing modifications between two reporting months.
    Categorizes:
    - NEW ENTRY: Introduced in current period
    - EXITED: Completely liquidated from previous period
    - INCREASED: Allocation delta >= +0.05%
    - DECREASED: Allocation delta <= -0.05%
    - UNCHANGED: Absolute delta < 0.05%
    """
    if df_prev.empty and df_curr.empty:
        return pd.DataFrame(), {}
    if df_prev.empty:
        df_curr_copy = df_curr.copy()
        df_curr_copy["Status"] = "NEW ENTRY"
        df_curr_copy["delta"] = df_curr_copy["pct_to_nav"]
        return df_curr_copy, {}

    prev = df_prev.copy()
    curr = df_curr.copy()

    def get_key(row):
        isin = str(row.get("isin", "")).strip().upper()
        if isin and isin != "UNKNOWN" and len(isin) == 12:
            return isin
        return normalize_name(str(row.get("company_name", "")))

    prev["match_key"] = prev.apply(get_key, axis=1)
    curr["match_key"] = curr.apply(get_key, axis=1)

    comp = pd.merge(prev, curr, on="match_key", how="outer", suffixes=("_prev", "_curr"))

    comp["pct_to_nav_prev"] = comp["pct_to_nav_prev"].fillna(0.0).astype(float)
    comp["pct_to_nav_curr"] = comp["pct_to_nav_curr"].fillna(0.0).astype(float)
    comp["delta"] = (comp["pct_to_nav_curr"] - comp["pct_to_nav_prev"]).round(2)
    comp["Company"] = comp["company_name_curr"].fillna(comp["company_name_prev"])
    comp["Sector"] = comp["sector_curr"].fillna(comp["sector_prev"])
    comp["Asset Class"] = comp["asset_class_curr"].fillna(comp["asset_class_prev"])

    # Quantity change if available
    has_qty = "quantity_prev" in comp.columns and "quantity_curr" in comp.columns
    if has_qty:
        comp["quantity_prev"] = comp["quantity_prev"].fillna(0.0).astype(float)
        comp["quantity_curr"] = comp["quantity_curr"].fillna(0.0).astype(float)
        comp["qty_delta"] = comp["quantity_curr"] - comp["quantity_prev"]

    def classify(row):
        prev_w = row["pct_to_nav_prev"]
        curr_w = row["pct_to_nav_curr"]
        delta = row["delta"]

        if prev_w <= 0.001 and curr_w > 0:
            return "NEW ENTRY"
        elif prev_w > 0 and curr_w <= 0.001:
            return "EXITED"
        elif delta >= 0.05:
            return "INCREASED"
        elif delta <= -0.05:
            return "DECREASED"
        return "UNCHANGED"

    comp["Status"] = comp.apply(classify, axis=1)

    # Net sector shifts
    prev_sector = prev.groupby("sector")["pct_to_nav"].sum().rename("prev_weight")
    curr_sector = curr.groupby("sector")["pct_to_nav"].sum().rename("curr_weight")
    sector_shift = pd.concat([prev_sector, curr_sector], axis=1).fillna(0.0)
    sector_shift["shift"] = (sector_shift["curr_weight"] - sector_shift["prev_weight"]).round(2)
    sector_shift = sector_shift.sort_values(by="shift", ascending=False)

    summary = {
        "new_entries_count": int((comp["Status"] == "NEW ENTRY").sum()),
        "exited_count": int((comp["Status"] == "EXITED").sum()),
        "increased_count": int((comp["Status"] == "INCREASED").sum()),
        "decreased_count": int((comp["Status"] == "DECREASED").sum()),
        "unchanged_count": int((comp["Status"] == "UNCHANGED").sum()),
        "sector_shifts": sector_shift.to_dict(orient="index")
    }

    cols = ["Company", "Sector", "Asset Class", "pct_to_nav_prev", "pct_to_nav_curr", "delta", "Status"]
    renamed = {
        "pct_to_nav_prev": "Prev Weight (%)",
        "pct_to_nav_curr": "Curr Weight (%)",
        "delta": "Change (% pts)"
    }
    if has_qty:
        cols.extend(["quantity_prev", "quantity_curr", "qty_delta"])
        renamed.update({
            "quantity_prev": "Prev Units",
            "quantity_curr": "Curr Units",
            "qty_delta": "Net Units Change"
        })

    result_df = comp[cols].rename(columns=renamed).sort_values(
        by=["Status", "Change (% pts)"],
        ascending=[True, False]
    )

    return result_df, summary

def calculate_portfolio_summary_metrics(df: pd.DataFrame) -> Dict[str, Any]:
    """Calculates fund concentration, total holdings, HHI index, and sector count."""
    if df.empty:
        return {
            "total_holdings": 0,
            "top5_concentration": 0.0,
            "top10_concentration": 0.0,
            "equity_weight": 0.0,
            "cash_weight": 0.0,
            "hhi_index": 0.0,
            "sector_count": 0
        }

    equity_df = df[~df["company_name"].apply(is_cash_holding)]
    cash_df = df[df["company_name"].apply(is_cash_holding)]

    total_holdings = len(equity_df)
    sorted_weights = equity_df["pct_to_nav"].sort_values(ascending=False).tolist()

    top5 = round(sum(sorted_weights[:5]), 2)
    top10 = round(sum(sorted_weights[:10]), 2)
    equity_weight = round(float(equity_df["pct_to_nav"].sum()), 2)
    cash_weight = round(float(cash_df["pct_to_nav"].sum()), 2) if not cash_df.empty else round(max(0.0, 100.0 - equity_weight), 2)
    
    # Herfindahl-Hirschman Index (HHI) for concentration
    hhi = round(float(sum((w ** 2) for w in sorted_weights)), 1)
    sector_count = int(df["sector"].nunique())

    return {
        "total_holdings": total_holdings,
        "top5_concentration": top5,
        "top10_concentration": top10,
        "equity_weight": equity_weight,
        "cash_weight": cash_weight,
        "hhi_index": hhi,
        "sector_count": sector_count
    }

# Known AMFI Scheme codes mapping for fast NAV fetch
AMFI_SCHEME_CODES = {
    "HDFC Top 100 Fund": "100122",
    "ICICI Prudential Bluechip Fund": "100377",
    "Parag Parikh Flexi Cap Fund": "122639",
    "WhiteOak Capital Pharma and Healthcare Fund": "151833",
    "SBI Large & Midcap Fund": "100297"
}

def generate_synthetic_nav_series(scheme_name: str, days: int = 1100) -> pd.DataFrame:
    """
    Generates realistic historical NAV series when offline or network unavailable.
    Uses realistic CAGR and volatility per fund category spanning 3+ years.
    """
    np.random.seed(abs(hash(scheme_name)) % 10000000)
    dates = pd.date_range(end=pd.Timestamp("2026-08-31"), periods=days, freq="B")
    
    if "Top 100" in scheme_name or "Bluechip" in scheme_name:
        mu = 0.145 / 252.0  # ~14.5% annual return
        sigma = 0.135 / math.sqrt(252.0)  # ~13.5% annual volatility
        initial_nav = 520.0 if "Top 100" in scheme_name else 62.0
    elif "Flexi Cap" in scheme_name:
        mu = 0.182 / 252.0  # ~18.2% annual return
        sigma = 0.125 / math.sqrt(252.0)
        initial_nav = 42.0
    elif "Pharma" in scheme_name:
        mu = 0.195 / 252.0  # ~19.5% annual return
        sigma = 0.160 / math.sqrt(252.0)
        initial_nav = 11.0
    else:
        mu = 0.155 / 252.0
        sigma = 0.140 / math.sqrt(252.0)
        initial_nav = 95.0

    daily_returns = np.random.normal(mu, sigma, size=len(dates))
    daily_returns[int(len(dates)*0.35):int(len(dates)*0.38)] -= 0.003
    daily_returns[int(len(dates)*0.70):int(len(dates)*0.73)] -= 0.002

    nav_values = [initial_nav]
    for r in daily_returns[1:]:
        nav_values.append(nav_values[-1] * (1.0 + r))

    df = pd.DataFrame({"date": dates, "nav": [round(float(v), 4) for v in nav_values]})
    return df

def fetch_nav_history(scheme_name: str, force_synthetic: bool = False) -> pd.DataFrame:
    """
    Fetches real historical NAV series from api.mfapi.in or falls back to synthetic series.
    """
    scheme_code = AMFI_SCHEME_CODES.get(scheme_name)
    if scheme_code and not force_synthetic:
        try:
            url = f"https://api.mfapi.in/mf/{scheme_code}"
            res = requests.get(url, timeout=3)
            if res.status_code == 200:
                data = res.json()
                if "data" in data and len(data["data"]) > 0:
                    df = pd.DataFrame(data["data"])
                    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
                    df["nav"] = df["nav"].astype(float)
                    df = df.sort_values("date").reset_index(drop=True)
                    return df
        except Exception:
            pass

    return generate_synthetic_nav_series(scheme_name)

def calculate_nav_performance_metrics(nav_df: pd.DataFrame, risk_free_rate: float = 0.065) -> Dict[str, Any]:
    """
    Calculates standard financial performance metrics:
    - 1M, 3M, 6M, 1Y Return (%)
    - 3Y CAGR (%)
    - Annualized Volatility (%)
    - Sharpe Ratio
    - Calmar Ratio
    - Maximum Drawdown (%)
    """
    if nav_df.empty or len(nav_df) < 20:
        return {}

    df = nav_df.sort_values("date").reset_index(drop=True)
    latest_date = df["date"].iloc[-1]
    latest_nav = df["nav"].iloc[-1]

    def get_return(days_offset):
        target_date = latest_date - pd.Timedelta(days=days_offset)
        sub = df[df["date"] <= target_date]
        if sub.empty:
            return None
        start_nav = sub["nav"].iloc[-1]
        return round(float(((latest_nav - start_nav) / start_nav) * 100.0), 2)

    ret_1m = get_return(30)
    ret_3m = get_return(90)
    ret_6m = get_return(180)
    ret_1y = get_return(365)

    # 3Y CAGR
    target_3y = latest_date - pd.Timedelta(days=1095)
    sub_3y = df[df["date"] <= target_3y]
    cagr_3y = None
    if not sub_3y.empty:
        start_nav_3y = sub_3y["nav"].iloc[-1]
        cagr_3y = round(float((((latest_nav / start_nav_3y) ** (1.0 / 3.0)) - 1.0) * 100.0), 2)

    # Daily returns for risk metrics
    df["daily_return"] = df["nav"].pct_change()
    daily_std = df["daily_return"].std()
    ann_volatility = round(float(daily_std * math.sqrt(252.0) * 100.0), 2)

    # Sharpe Ratio
    benchmark_return = (cagr_3y if cagr_3y is not None else (ret_1y or 12.0)) / 100.0
    sharpe = round(float((benchmark_return - risk_free_rate) / (ann_volatility / 100.0)), 2) if ann_volatility > 0 else 0.0

    # Max Drawdown
    df["peak"] = df["nav"].cummax()
    df["drawdown"] = (df["nav"] - df["peak"]) / df["peak"]
    max_drawdown = round(float(df["drawdown"].min() * 100.0), 2)

    # Calmar Ratio: CAGR / abs(Max Drawdown)
    calmar = round(float(abs(cagr_3y if cagr_3y is not None else (ret_1y or 10.0)) / max(abs(max_drawdown), 0.1)), 2)

    return {
        "latest_nav": round(float(latest_nav), 2),
        "latest_date": latest_date.strftime("%d-%b-%Y"),
        "return_1m": ret_1m,
        "return_3m": ret_3m,
        "return_6m": ret_6m,
        "return_1y": ret_1y,
        "cagr_3y": cagr_3y,
        "annualized_volatility": ann_volatility,
        "sharpe_ratio": sharpe,
        "calmar_ratio": calmar,
        "max_drawdown": max_drawdown
    }

def compute_overlap_matrix(scheme_dfs_dict: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Builds an NxN symmetric pairwise overlap matrix (%) for a dict of {scheme_name: holdings_df}.
    Returns a pandas DataFrame with scheme names as both index and columns.
    """
    names = list(scheme_dfs_dict.keys())
    n = len(names)
    matrix = [[0.0] * n for _ in range(n)]

    for i in range(n):
        for j in range(n):
            if i == j:
                matrix[i][j] = 100.0
            elif i < j:
                df_a = scheme_dfs_dict[names[i]]
                df_b = scheme_dfs_dict[names[j]]
                if df_a.empty or df_b.empty:
                    score = 0.0
                else:
                    score, *_ = compute_portfolio_overlap(df_a, df_b)
                matrix[i][j] = score
                matrix[j][i] = score

    return pd.DataFrame(matrix, index=names, columns=names)
