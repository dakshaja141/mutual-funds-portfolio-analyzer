"""
Comprehensive Evaluation Engine: Manual vs. AI-Powered Mutual Fund Extraction.
Quantifies processing speed, field-level accuracy, error rates, and human correction reduction.
"""

import time
import pandas as pd
from typing import Dict, Any, Tuple, Optional

# Official Verified Ground Truth Sample for WhiteOak Capital Pharma and Healthcare Fund (July 2026)
GROUND_TRUTH_WHITEOAK_JULY_2026 = [
    {"company_name": "Sun Pharmaceutical Industries Limited", "isin": "INE044A01036", "sector": "Pharmaceuticals & Biotechnology", "pct_to_nav": 8.61},
    {"company_name": "Torrent Pharmaceuticals Limited", "isin": "INE685A01028", "sector": "Pharmaceuticals & Biotechnology", "pct_to_nav": 7.81},
    {"company_name": "Cipla Limited", "isin": "INE059A01026", "sector": "Pharmaceuticals & Biotechnology", "pct_to_nav": 5.99},
    {"company_name": "Apollo Hospitals Enterprise Limited", "isin": "INE437A01024", "sector": "Healthcare Services", "pct_to_nav": 5.04},
    {"company_name": "Laurus Labs Limited", "isin": "INE947Q01028", "sector": "Pharmaceuticals & Biotechnology", "pct_to_nav": 4.94},
    {"company_name": "Max Healthcare Institute Limited", "isin": "INE027H01010", "sector": "Healthcare Services", "pct_to_nav": 4.24},
    {"company_name": "Aurobindo Pharma Limited", "isin": "INE406A01037", "sector": "Pharmaceuticals & Biotechnology", "pct_to_nav": 4.08},
    {"company_name": "Divi's Laboratories Limited", "isin": "INE361B01024", "sector": "Pharmaceuticals & Biotechnology", "pct_to_nav": 3.86},
    {"company_name": "Sai Life Sciences Limited", "isin": "INE982W01015", "sector": "Pharmaceuticals & Biotechnology", "pct_to_nav": 3.18},
    {"company_name": "Dr. Reddy's Laboratories Limited", "isin": "INE089A01023", "sector": "Pharmaceuticals & Biotechnology", "pct_to_nav": 3.12},
    {"company_name": "Mankind Pharma Limited", "isin": "INE634S01028", "sector": "Pharmaceuticals & Biotechnology", "pct_to_nav": 2.93},
    {"company_name": "Fortis Healthcare Limited", "isin": "INE061F01013", "sector": "Healthcare Services", "pct_to_nav": 2.89},
    {"company_name": "JB Chemicals & Pharmaceuticals Limited", "isin": "INE572A01028", "sector": "Pharmaceuticals & Biotechnology", "pct_to_nav": 2.74}
]

# Official Verified Ground Truth Sample for HDFC Top 100 Fund (July 2026)
GROUND_TRUTH_HDFC_JULY_2026 = [
    {"company_name": "HDFC Bank Limited", "isin": "INE040A01034", "sector": "Financial Services", "pct_to_nav": 9.85},
    {"company_name": "ICICI Bank Limited", "isin": "INE090A01021", "sector": "Financial Services", "pct_to_nav": 8.32},
    {"company_name": "Reliance Industries Limited", "isin": "INE002A01018", "sector": "Oil Gas & Consumable Fuels", "pct_to_nav": 7.72},
    {"company_name": "Infosys Limited", "isin": "INE009A01021", "sector": "Information Technology", "pct_to_nav": 6.81},
    {"company_name": "Larsen & Toubro Limited", "isin": "INE018A01030", "sector": "Construction", "pct_to_nav": 4.99},
    {"company_name": "Tata Consultancy Services Limited", "isin": "INE467B01029", "sector": "Information Technology", "pct_to_nav": 4.60},
    {"company_name": "ITC Limited", "isin": "INE154A01025", "sector": "Fast Moving Consumer Goods", "pct_to_nav": 4.53},
    {"company_name": "Bharti Airtel Limited", "isin": "INE397D01024", "sector": "Telecommunication", "pct_to_nav": 4.26},
    {"company_name": "Axis Bank Limited", "isin": "INE238A01034", "sector": "Financial Services", "pct_to_nav": 4.16},
    {"company_name": "State Bank of India", "isin": "INE062A01020", "sector": "Financial Services", "pct_to_nav": 3.93}
]

def run_evaluation(ai_holdings: list, ground_truth: list, manual_time_sec: float = 1200.0, ai_time_sec: float = 8.5) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Evaluates AI extraction against Ground Truth dataset.
    Returns:
        comparison_df: Detailed row-by-row match DataFrame
        metrics: Dictionary of benchmark statistics
    """
    gt_df = pd.DataFrame(ground_truth)
    ai_df = pd.DataFrame(ai_holdings) if ai_holdings else pd.DataFrame(columns=["company_name", "pct_to_nav", "sector"])

    def clean_key(val):
        if not val or not isinstance(val, str):
            return ""
        s = val.upper().replace("LIMITED", "").replace("LTD", "").replace(".", "").strip()
        return "".join(c for c in s if c.isalnum())[:12]

    gt_df["match_key"] = gt_df["company_name"].apply(clean_key)
    ai_df["match_key"] = ai_df["company_name"].apply(clean_key)

    merged = pd.merge(gt_df, ai_df, on="match_key", how="outer", suffixes=("_gt", "_ai"))

    # Compute matches and deviations
    merged["pct_to_nav_gt"] = merged["pct_to_nav_gt"].fillna(0.0).astype(float)
    merged["pct_to_nav_ai"] = merged["pct_to_nav_ai"].fillna(0.0).astype(float)
    merged["weight_diff"] = (merged["pct_to_nav_ai"] - merged["pct_to_nav_gt"]).abs().round(3)
    merged["name_match"] = merged["company_name_gt"].notna() & merged["company_name_ai"].notna()
    merged["exact_weight_match"] = merged["weight_diff"] <= 0.05
    merged["accurate_row"] = merged["name_match"] & merged["exact_weight_match"]

    total_gt = len(gt_df)
    matched_holdings = int(merged["name_match"].sum())
    accurate_holdings = int(merged["accurate_row"].sum())
    hallucinations = int((merged["company_name_gt"].isna() & merged["company_name_ai"].notna()).sum())
    omissions = int((merged["company_name_gt"].notna() & merged["company_name_ai"].isna()).sum())
    human_corrections = (total_gt - accurate_holdings) + hallucinations

    holding_recall = round((matched_holdings / total_gt) * 100.0, 2) if total_gt > 0 else 0.0
    weight_accuracy = round((accurate_holdings / total_gt) * 100.0, 2) if total_gt > 0 else 0.0
    speedup = round(manual_time_sec / max(ai_time_sec, 0.1), 1)

    # Time saved: manual time - (ai time + human corrections * 20s)
    correction_time_sec = human_corrections * 20.0
    total_ai_workflow_sec = ai_time_sec + correction_time_sec
    time_saved_pct = round(((manual_time_sec - total_ai_workflow_sec) / manual_time_sec) * 100.0, 1)

    metrics = {
        "manual_time_sec": manual_time_sec,
        "ai_time_sec": ai_time_sec,
        "speedup_factor": speedup,
        "time_saved_pct": time_saved_pct,
        "total_ground_truth": total_gt,
        "matched_holdings": matched_holdings,
        "holding_recall_pct": holding_recall,
        "accurate_holdings": accurate_holdings,
        "weight_accuracy_pct": weight_accuracy,
        "omissions_count": omissions,
        "hallucinations_count": hallucinations,
        "human_corrections_required": human_corrections,
        "estimated_correction_time_sec": correction_time_sec
    }

    display_df = merged[[
        "company_name_gt", "company_name_ai", "pct_to_nav_gt", "pct_to_nav_ai", "weight_diff", "accurate_row"
    ]].rename(columns={
        "company_name_gt": "Ground Truth Stock",
        "company_name_ai": "Extracted AI Stock",
        "pct_to_nav_gt": "GT Weight (%)",
        "pct_to_nav_ai": "AI Weight (%)",
        "weight_diff": "Abs Error (%)",
        "accurate_row": "Validated Match"
    })

    return display_df, metrics
