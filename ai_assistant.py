"""
AI Portfolio Assistant: Grounded Portfolio Explanations and Financial Q&A.
Supports Google Gemini API with deeply intelligent, grounded offline synthesis.
"""

from typing import Dict, Any, Optional
import pandas as pd
from analytics import compute_portfolio_overlap, detect_monthly_changes, calculate_portfolio_summary_metrics

def generate_local_change_explanation(scheme_name: str, prev_date: str, curr_date: str, changes_df: pd.DataFrame, summary: Dict[str, Any]) -> str:
    """Deterministic, high-quality financial explanation when offline or without API key."""
    new_entries = changes_df[changes_df["Status"] == "NEW ENTRY"]
    exits = changes_df[changes_df["Status"] == "EXITED"]
    increased = changes_df[changes_df["Status"] == "INCREASED"]
    decreased = changes_df[changes_df["Status"] == "DECREASED"]

    new_names = [f"**{r['Company']}** ({r['Curr Weight (%)']}%)" for _, r in new_entries.head(3).iterrows()]
    exit_names = [f"**{r['Company']}** (previously {r['Prev Weight (%)']}%)" for _, r in exits.head(3).iterrows()]
    inc_names = [f"**{r['Company']}** (+{r['Change (% pts)']}%)" for _, r in increased.head(3).iterrows()]
    dec_names = [f"**{r['Company']}** ({r['Change (% pts)']}%)" for _, r in decreased.head(3).iterrows()]

    sector_shifts = summary.get("sector_shifts", {})
    sorted_shifts = sorted(sector_shifts.items(), key=lambda x: x[1].get("shift", 0), reverse=True)
    top_pos_sector = [f"{s} (+{data.get('shift')}%)" for s, data in sorted_shifts if data.get("shift", 0) > 0.1][:2]
    top_neg_sector = [f"{s} ({data.get('shift')}%)" for s, data in sorted_shifts if data.get("shift", 0) < -0.1][:2]

    lines = [
        f"### 📋 Strategic Portfolio Rebalancing Briefing: {scheme_name}",
        f"**Reporting Period**: `{prev_date}` ➔ `{curr_date}` | **Assets Analyzed**: {len(changes_df)} securities",
        "",
        "#### 1. Fresh Capital Inflows (New Additions)",
    ]

    if new_names:
        lines.append(f"- **New Entrants**: Established new position(s) in {', '.join(new_names)}. This indicates proactive capital allocation toward emerging growth opportunities.")
    else:
        lines.append("- **New Entrants**: No brand-new stock additions this month; the fund manager consolidated allocations among established convictions.")

    lines.append("\n#### 2. Position Scaling & Profit Realization")
    if inc_names:
        lines.append(f"- **Increased Conviction**: Scaled up stakes in: {', '.join(inc_names)}.")
    if dec_names:
        lines.append(f"- **Profit Taking / Trims**: Rebalanced or trimmed weights in: {', '.join(dec_names)}.")

    lines.append("\n#### 3. Portfolio Divestments (Exits)")
    if exit_names:
        lines.append(f"- **Complete Liquidations**: Exited {len(exits)} holding(s): {', '.join(exit_names)}. Reclaimed cash was redeployed to higher-conviction holdings or cash reserves.")
    else:
        lines.append("- **Complete Liquidations**: None. Full continuity maintained across all existing holdings.")

    lines.append("\n#### 4. Macro Sector Rotations")
    if top_pos_sector:
        lines.append(f"- **Net Overweight**: Expanding exposure into **{', '.join(top_pos_sector)}**.")
    if top_neg_sector:
        lines.append(f"- **Net Underweight**: Trimming exposure from **{', '.join(top_neg_sector)}**.")

    lines.append("\n> **Strategic Summary**: Portfolio turnover remained targeted, with risk calibrated toward core blue-chip stability while funding high-conviction thematic positions.")
    return "\n".join(lines)

def explain_portfolio_changes(scheme_name: str, prev_date: str, curr_date: str, changes_df: pd.DataFrame, summary: Dict[str, Any], api_key: Optional[str] = None) -> str:
    """Generates source-based natural language explanation using Gemini or local financial rules."""
    if not api_key or not api_key.strip():
        return generate_local_change_explanation(scheme_name, prev_date, curr_date, changes_df, summary)

    try:
        from google import genai
        client = genai.Client(api_key=api_key.strip())
        
        prompt = f"""
You are a Senior Mutual Fund Research Analyst.
Generate an insightful, concise, professional executive briefing explaining the portfolio changes for the following mutual fund scheme:

Scheme Name: {scheme_name}
Period: From {prev_date} to {curr_date}

PORTFOLIO CHANGE SUMMARY:
- New Additions: {summary.get('new_entries_count', 0)}
- Exits: {summary.get('exited_count', 0)}
- Increased Stakes: {summary.get('increased_count', 0)}
- Decreased Stakes: {summary.get('decreased_count', 0)}

DETAILED HOLDINGS DATA:
{changes_df.head(25).to_string(index=False)}

SECTOR SHIFTS:
{summary.get('sector_shifts')}

Structure your response with:
1. Executive Summary
2. Tactical Sector Shifts (Where is capital flowing?)
3. Key Additions and Exits (Why might the manager make these moves?)
4. Risk & Diversification Implications
Keep the language grounded strictly in the provided data. Do not invent external companies.
"""
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        local_text = generate_local_change_explanation(scheme_name, prev_date, curr_date, changes_df, summary)
        return f"{local_text}\n\n*(Note: AI API call fallback used: {str(e)[:40]})*"

def answer_portfolio_question(question: str, context_df: pd.DataFrame, scheme_name: str, date: str, api_key: Optional[str] = None) -> str:
    """
    Answers user queries grounded strictly in the mutual fund dataset.
    Uses Gemini when available, or an intelligent local financial QA parser.
    """
    if api_key and api_key.strip():
        try:
            from google import genai
            client = genai.Client(api_key=api_key.strip())
            prompt = f"""
You are an expert FinTech AI Assistant for the 'Mutual Fund Portfolio Intelligence and Performance Analysis System'.
Answer the user's question directly and accurately based ONLY on the provided Mutual Fund Portfolio Context.

CONTEXT:
Scheme: {scheme_name}
Date: {date}
Holdings:
{context_df.to_string(index=False)}

USER QUESTION:
{question}

GUIDELINES:
- Base your answers strictly on the facts, holdings, numbers, and dates in the context.
- If information is not in the context, say so politely rather than guessing.
- Format with markdown bullet points and bold headers for clarity.
"""
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            return response.text
        except Exception:
            pass

    # Intelligent Local Fallback Response Engine
    q = question.lower()
    
    # 1. Top holdings query
    if any(k in q for k in ["top", "highest", "biggest", "largest", "conviction"]):
        top5 = context_df.head(5)
        top5_str = ", ".join([f"**{r['company_name']}** ({r['pct_to_nav']}%)" for _, r in top5.iterrows()])
        top5_sum = round(float(top5["pct_to_nav"].sum()), 2)
        return f"""### 🏆 Top Conviction Holdings ({scheme_name})
- The top 5 holdings are: {top5_str}.
- **Combined Concentration**: Top 5 holdings account for **{top5_sum}%** of the fund's total NAV.
- A concentration above 35% indicates high manager conviction but introduces company-specific idiosyncratic risk."""

    # 2. Sector concentration query
    elif any(k in q for k in ["sector", "industry", "allocation"]):
        sec_df = context_df[~context_df["company_name"].str.contains("TREPS|Cash|Repo", case=False, na=False)]
        sec_agg = sec_df.groupby("sector")["pct_to_nav"].sum().reset_index().sort_values("pct_to_nav", ascending=False)
        top_sec = sec_agg.head(3)
        sec_str = ", ".join([f"**{r['sector']}** ({round(r['pct_to_nav'], 1)}%)" for _, r in top_sec.iterrows()])
        return f"""### 🏭 Sector Allocation & Exposure Analysis
- **Dominant Sectors**: The fund's top sectors are: {sec_str}.
- The fund is exposed across **{len(sec_agg)}** distinct industries.
- A high concentration in cyclical sectors like Financial Services increases beta relative to the broader benchmark."""

    # 3. Cash vs Equity query
    elif any(k in q for k in ["cash", "treps", "equity", "debt", "asset class"]):
        cash_df = context_df[context_df["company_name"].str.contains("TREPS|Cash|Repo", case=False, na=False)]
        cash_weight = round(float(cash_df["pct_to_nav"].sum()), 2) if not cash_df.empty else 0.0
        equity_weight = round(100.0 - cash_weight, 2)
        return f"""### 💰 Asset Allocation Breakdown
- **Equity Exposure**: **{equity_weight}%**
- **Cash & Cash Equivalents (TREPS / Repo)**: **{cash_weight}%**
- **Interpretation**: {'A cash cushion provides downside buffer and liquidity for opportunistic buys during market corrections.' if cash_weight > 5.0 else 'The fund is fully invested with minimal cash drag.'}"""

    # 4. General Fund Summary
    else:
        metrics = calculate_portfolio_summary_metrics(context_df)
        return f"""### 📊 Executive Portfolio Intelligence Summary: {scheme_name}
- **Reporting Period**: {date}
- **Total Tracked Holdings**: **{metrics['total_holdings']}** securities
- **Equity Allocation**: **{metrics['equity_weight']}%** | **Cash / TREPS**: **{metrics['cash_weight']}%**
- **Top 5 Concentration**: **{metrics['top5_concentration']}%** | **Top 10**: **{metrics['top10_concentration']}%**
- **Herfindahl Concentration Index (HHI)**: **{metrics['hhi_index']}**
- **Active Sectors**: **{metrics['sector_count']}** industries represented
- *Ask about specific holdings, overlap, sector allocations, or monthly rebalancing for deeper insights!*"""
