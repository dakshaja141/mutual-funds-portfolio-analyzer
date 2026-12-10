"""
AI-Powered Mutual Fund Portfolio Intelligence and Performance Analysis System
Vishwakarma Institute of Technology, Pune - Department of AI & Data Science
Group No: TY_C_15 (Academic Year 2026-27)
"""

import os
import tempfile
import pandas as pd
import numpy as np
import streamlit as st

# Dual-Engine Visualization (Plotly preferred, Streamlit native fallback)
try:
    import plotly.express as px
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

from database import (
    init_db,
    save_extracted_portfolio,
    load_all_portfolio_data,
    get_schemes,
    get_unique_amcs,
    get_reporting_periods,
    get_portfolio_holdings,
    clear_all_data,
)
from analytics import (
    compute_portfolio_overlap,
    detect_monthly_changes,
    compute_overlap_matrix,
    calculate_portfolio_summary_metrics,
    fetch_nav_history,
    calculate_nav_performance_metrics,
    AMFI_SCHEME_CODES
)
from extractor import extract_factsheet
from evaluator import (
    run_evaluation,
    GROUND_TRUTH_WHITEOAK_JULY_2026,
    GROUND_TRUTH_HDFC_JULY_2026,
)
from ai_assistant import (
    explain_portfolio_changes,
    answer_portfolio_question,
    generate_local_change_explanation,
)
from sample_data import seed_database

# -----------------------------------------------------------------------------
# PAGE CONFIGURATION & STYLING
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Mutual Fund Portfolio Intelligence | VIT TY_C_15",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.1rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #4B5563;
        margin-bottom: 1.2rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 12px 16px;
        text-align: center;
    }
    .metric-title {
        font-size: 0.85rem;
        color: #64748B;
        text-transform: uppercase;
        font-weight: 600;
    }
    .metric-val {
        font-size: 1.6rem;
        font-weight: 700;
        color: #0F172A;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Database
init_db()

# Auto-seed sample database if empty
all_data_init = load_all_portfolio_data()
if all_data_init.empty:
    seed_database()

# -----------------------------------------------------------------------------
# SIDEBAR CONTROLS
# -----------------------------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/bullish.png", width=64)
    st.markdown("### **MF Portfolio Intelligence**")
    st.caption("FinTech + Data Analytics + AI | VIT Pune TY_C_15")
    st.markdown("---")
    
    st.subheader("🔑 AI Configuration")
    api_key_input = st.text_input(
        "Google Gemini API Key",
        value=os.environ.get("GEMINI_API_KEY", ""),
        type="password",
        help="Optional. Enables real-time Gemini generation. If left blank, offline grounded analytics will be used.",
    )
    if api_key_input:
        st.success("Gemini API Key active")
    else:
        st.info("Operating in Offline / Local Grounded Mode")

    st.markdown("---")
    st.subheader("Database Management")
    if st.button("Reload Sample Benchmark Data"):
        seed_database()
        st.success("Sample portfolios loaded!")
        st.rerun()

    if st.button("Clear All Data", type="secondary"):
        clear_all_data()
        st.warning("Database cleared.")
        st.rerun()

    st.markdown("---")
    st.caption("Academic Year 2026-27 | Semester 5\nGuide: Prof. Ganesh Shankar Ubale")

# -----------------------------------------------------------------------------
# HEADER
# -----------------------------------------------------------------------------
st.markdown('<div class="main-header">AI-Powered Mutual Fund Portfolio Intelligence & Analytics</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Automated Fact Sheet Extraction, Cross-Scheme Overlap, Historical Rebalancing Detection & Performance Analysis</div>', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# TABS NAVIGATION
# -----------------------------------------------------------------------------
tabs = st.tabs([
    "📊 Fund Explorer",
    "⚖️ Portfolio Comparison",
    "🔀 Overlap Detection",
    "🔄 Historical Change Detection",
    "📈 NAV Performance Analysis",
    "🤖 AI Portfolio Assistant",
    "⏱️ Manual vs AI Evaluation",
    "📥 Extract & Manage Data",
    "📑 Project Report & FF-180"
])

# =============================================================================
# TAB 1: FUND EXPLORER & OVERVIEW
# =============================================================================
with tabs[0]:
    st.subheader("Portfolio Holdings & Allocation Explorer")
    
    schemes = get_schemes()
    if not schemes:
        st.info("No mutual fund data in the database. Go to 'Extract & Manage Data' or click 'Reload Sample Benchmark Data' in the sidebar.")
    else:
        col_s1, col_s2 = st.columns([2, 1])
        with col_s1:
            selected_scheme = st.selectbox("Select Mutual Fund Scheme", schemes, key="explore_scheme")
        with col_s2:
            dates = get_reporting_periods(selected_scheme)
            selected_date = st.selectbox("Select Reporting Period", dates, key="explore_date")

        holdings_df = get_portfolio_holdings(selected_scheme, selected_date)
        
        if not holdings_df.empty:
            metrics = calculate_portfolio_summary_metrics(holdings_df)
            
            # KPI Cards
            k1, k2, k3, k4, k5 = st.columns(5)
            k1.metric("Total Holdings", metrics["total_holdings"])
            k2.metric("Equity Exposure", f"{metrics['equity_weight']}%")
            k3.metric("Cash & TREPS", f"{metrics['cash_weight']}%")
            k4.metric("Top 5 Concentration", f"{metrics['top5_concentration']}%")
            k5.metric("Top 10 Concentration", f"{metrics['top10_concentration']}%")

            st.markdown("---")
            
            # Charts: Asset Allocation & Sector Allocation
            ch1, ch2 = st.columns([1, 1])
            with ch1:
                st.markdown("##### Asset Allocation Breakdown")
                asset_agg = holdings_df.groupby("asset_class")["pct_to_nav"].sum().reset_index()
                if HAS_PLOTLY:
                    fig_asset = px.pie(
                        asset_agg,
                        names="asset_class",
                        values="pct_to_nav",
                        hole=0.45,
                        color_discrete_sequence=px.colors.qualitative.Pastel
                    )
                    fig_asset.update_traces(textposition='inside', textinfo='percent+label')
                    fig_asset.update_layout(showlegend=False, margin=dict(t=20, b=20, l=20, r=20), height=320)
                    st.plotly_chart(fig_asset, use_container_width=True)
                else:
                    st.bar_chart(asset_agg.set_index("asset_class")["pct_to_nav"])

            with ch2:
                st.markdown("##### Sector Allocation Breakdown (%)")
                sector_df = holdings_df[~holdings_df["company_name"].str.contains("TREPS|Repo|Cash|Reverse Repo", case=False, na=False)]
                sector_agg = sector_df.groupby("sector")["pct_to_nav"].sum().reset_index().sort_values("pct_to_nav", ascending=True)
                if HAS_PLOTLY:
                    fig_sec = px.bar(
                        sector_agg,
                        x="pct_to_nav",
                        y="sector",
                        orientation="h",
                        text="pct_to_nav",
                        color="pct_to_nav",
                        color_continuous_scale="Blues"
                    )
                    fig_sec.update_layout(coloraxis_showscale=False, margin=dict(t=20, b=20, l=20, r=20), height=320)
                    st.plotly_chart(fig_sec, use_container_width=True)
                else:
                    st.bar_chart(sector_agg.set_index("sector")["pct_to_nav"])

            # Top Holdings Bar Chart
            st.markdown("##### Top 10 Holdings by Weight (%)")
            top10_df = holdings_df.head(10).sort_values("pct_to_nav", ascending=True)
            if HAS_PLOTLY:
                fig_top10 = px.bar(
                    top10_df,
                    x="pct_to_nav",
                    y="company_name",
                    orientation="h",
                    text="pct_to_nav",
                    color="pct_to_nav",
                    color_continuous_scale="Teal"
                )
                fig_top10.update_layout(coloraxis_showscale=False, height=350, margin=dict(t=20, b=20, l=20, r=20))
                st.plotly_chart(fig_top10, use_container_width=True)
            else:
                st.bar_chart(top10_df.set_index("company_name")["pct_to_nav"])

            # Full Holdings Table
            st.markdown("##### Detailed Portfolio Holdings Table")
            search_query = st.text_input("🔍 Search Company / Sector / ISIN", "")
            filtered_df = holdings_df.copy()
            if search_query:
                mask = (
                    filtered_df["company_name"].str.contains(search_query, case=False, na=False) |
                    filtered_df["sector"].str.contains(search_query, case=False, na=False) |
                    filtered_df["isin"].str.contains(search_query, case=False, na=False)
                )
                filtered_df = filtered_df[mask]

            st.dataframe(
                filtered_df.rename(columns={
                    "asset_class": "Asset Class",
                    "company_name": "Company Name",
                    "isin": "ISIN",
                    "sector": "Sector / Industry",
                    "quantity": "Quantity",
                    "market_value_lakhs": "Market Value (₹ Lakhs)",
                    "pct_to_nav": "% to NAV"
                }),
                use_container_width=True
            )

# =============================================================================
# TAB 2: PORTFOLIO COMPARISON (MULTI-FUND)
# =============================================================================
with tabs[1]:
    st.subheader("Cross-Scheme Portfolio Comparison & Overlap Matrix")
    st.markdown("Compare asset allocation, sector exposure, and pairwise overlap across multiple mutual funds side-by-side.")
    
    schemes = get_schemes()
    if len(schemes) < 2:
        st.warning("Please load or extract at least 2 mutual funds to run comparisons.")
    else:
        selected_schemes = st.multiselect(
            "Select 2 to 4 Schemes to Compare",
            options=schemes,
            default=schemes[:min(3, len(schemes))]
        )
        
        if len(selected_schemes) >= 2:
            comp_data = []
            sector_comparison_list = []
            asset_comparison_list = []
            scheme_dfs_dict = {}

            for s in selected_schemes:
                dates = get_reporting_periods(s)
                latest_d = dates[0] if dates else ""
                h_df = get_portfolio_holdings(s, latest_d)
                scheme_dfs_dict[s] = h_df
                metrics = calculate_portfolio_summary_metrics(h_df)
                metrics["Scheme"] = s
                metrics["Period"] = latest_d
                comp_data.append(metrics)

                # Sector series
                sec_df = h_df[~h_df["company_name"].str.contains("TREPS|Repo|Cash|Reverse Repo", case=False, na=False)]
                s_agg = sec_df.groupby("sector")["pct_to_nav"].sum().reset_index()
                s_agg["Scheme"] = s
                sector_comparison_list.append(s_agg)

                # Asset series
                a_agg = h_df.groupby("asset_class")["pct_to_nav"].sum().reset_index()
                a_agg["Scheme"] = s
                asset_comparison_list.append(a_agg)

            # Overview Comparison Cards Table
            st.markdown("##### Fund Key Metrics Comparison")
            metrics_df = pd.DataFrame(comp_data)[[
                "Scheme", "Period", "total_holdings", "equity_weight", "cash_weight",
                "top5_concentration", "top10_concentration", "hhi_index", "sector_count"
            ]].rename(columns={
                "total_holdings": "Holdings Count",
                "equity_weight": "Equity (%)",
                "cash_weight": "Cash (%)",
                "top5_concentration": "Top 5 (%)",
                "top10_concentration": "Top 10 (%)",
                "hhi_index": "HHI Concentration",
                "sector_count": "Active Sectors"
            })
            st.dataframe(metrics_df, use_container_width=True)

            # Pairwise Overlap Matrix Heatmap
            st.markdown("##### Multi-Scheme Pairwise Overlap Matrix (%)")
            overlap_matrix_df = compute_overlap_matrix(scheme_dfs_dict)
            if HAS_PLOTLY:
                fig_heat = px.imshow(
                    overlap_matrix_df,
                    text_auto=True,
                    aspect="auto",
                    color_continuous_scale="Blues",
                    labels=dict(color="Overlap %")
                )
                fig_heat.update_layout(height=320, margin=dict(t=20, b=20, l=20, r=20))
                st.plotly_chart(fig_heat, use_container_width=True)
            else:
                st.dataframe(overlap_matrix_df, use_container_width=True)

            # Sector Comparison Bar Chart
            st.markdown("##### Sector Allocation Comparison (%)")
            all_sectors = pd.concat(sector_comparison_list)
            if HAS_PLOTLY:
                fig_sec_comp = px.bar(
                    all_sectors,
                    x="sector",
                    y="pct_to_nav",
                    color="Scheme",
                    barmode="group",
                    labels={"pct_to_nav": "% of NAV", "sector": "Sector / Industry"},
                    height=400
                )
                fig_sec_comp.update_layout(margin=dict(t=20, b=40, l=20, r=20), xaxis_tickangle=-30)
                st.plotly_chart(fig_sec_comp, use_container_width=True)
            else:
                piv_sec = all_sectors.pivot_table(index="sector", columns="Scheme", values="pct_to_nav", fill_value=0.0)
                st.bar_chart(piv_sec)

# =============================================================================
# TAB 3: PORTFOLIO OVERLAP DETECTION
# =============================================================================
with tabs[2]:
    st.subheader("Portfolio Overlap & Common Holdings Detection")
    st.markdown("Calculates identical security exposure between two mutual fund schemes: $\\text{Overlap} = \\sum \\min(W_A, W_B)$.")

    schemes = get_schemes()
    if len(schemes) < 2:
        st.warning("Need at least 2 schemes in the database to detect overlap.")
    else:
        c_ov1, c_ov2 = st.columns(2)
        with c_ov1:
            fund_a = st.selectbox("Select Fund A", schemes, index=0, key="ov_fund_a")
            dates_a = get_reporting_periods(fund_a)
            date_a = st.selectbox(f"Date for {fund_a}", dates_a, key="ov_date_a")
        with c_ov2:
            default_b_idx = 1 if len(schemes) > 1 else 0
            fund_b = st.selectbox("Select Fund B", schemes, index=default_b_idx, key="ov_fund_b")
            dates_b = get_reporting_periods(fund_b)
            date_b = st.selectbox(f"Date for {fund_b}", dates_b, key="ov_date_b")

        df_a = get_portfolio_holdings(fund_a, date_a)
        df_b = get_portfolio_holdings(fund_b, date_b)

        total_overlap, holdings_jaccard, common_df, unique_a_df, unique_b_df, ov_summary = compute_portfolio_overlap(df_a, df_b)

        # Overlap Summary KPI Cards
        ov_col1, ov_col2, ov_col3, ov_col4 = st.columns(4)
        ov_col1.metric("Portfolio Overlap", f"{total_overlap}%", help="Sum of minimum weights across all shared stocks")
        ov_col2.metric("Common Stocks", len(common_df))
        ov_col3.metric("Stock Overlap (Jaccard)", f"{ov_summary.get('jaccard_similarity_pct', 0)}%")
        ov_col4.metric("Shared Allocation in A", f"{ov_summary.get('overlapping_weight_in_a_pct', 0)}%")

        st.markdown("---")

        if not common_df.empty:
            st.markdown("##### Common Holdings Contribution to Overlap (%)")
            if HAS_PLOTLY:
                fig_ov = px.bar(
                    common_df.head(12),
                    x="Company",
                    y=["Fund A (%)", "Fund B (%)", "Overlap Contribution (%)"],
                    barmode="group",
                    labels={"value": "Weight (%)", "variable": "Metric"},
                    height=380,
                    color_discrete_sequence=["#3B82F6", "#10B981", "#F59E0B"]
                )
                fig_ov.update_layout(margin=dict(t=20, b=50, l=20, r=20), xaxis_tickangle=-30)
                st.plotly_chart(fig_ov, use_container_width=True)
            else:
                st.bar_chart(common_df.head(10).set_index("Company")[["Fund A (%)", "Fund B (%)", "Overlap Contribution (%)"]])

            sub_tab1, sub_tab2, sub_tab3 = st.tabs(["🤝 Common Stocks", f"📌 Exclusive to {fund_a[:22]}", f"📌 Exclusive to {fund_b[:22]}"])
            with sub_tab1:
                st.dataframe(common_df, use_container_width=True)
            with sub_tab2:
                st.dataframe(unique_a_df, use_container_width=True)
            with sub_tab3:
                st.dataframe(unique_b_df, use_container_width=True)
        else:
            st.success("No overlapping equity holdings found between these two schemes! Excellent diversification.")

# =============================================================================
# TAB 4: HISTORICAL CHANGE DETECTION
# =============================================================================
with tabs[3]:
    st.subheader("Historical Portfolio Change Detection (Month-over-Month)")
    st.markdown("Identifies new stock entries, exits, increased convictions, and reduced allocations between two reporting periods.")

    schemes = get_schemes()
    selected_scheme_hist = st.selectbox("Select Mutual Fund Scheme", schemes, key="hist_scheme")
    avail_dates = get_reporting_periods(selected_scheme_hist)

    if len(avail_dates) < 2:
        st.info(f"Only 1 reporting period found for {selected_scheme_hist}. Select HDFC Top 100 Fund or WhiteOak Capital Pharma Fund (both have July and August 2026 data).")
    else:
        c_h1, c_h2 = st.columns(2)
        with c_h1:
            prev_d = st.selectbox("Previous Period", avail_dates, index=1, key="hist_prev_d")
        with c_h2:
            curr_d = st.selectbox("Current Period", avail_dates, index=0, key="hist_curr_d")

        df_prev = get_portfolio_holdings(selected_scheme_hist, prev_d)
        df_curr = get_portfolio_holdings(selected_scheme_hist, curr_d)

        changes_df, summary = detect_monthly_changes(df_prev, df_curr)

        # Summary Metric Badges
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("🟢 New Entries", summary.get("new_entries_count", 0))
        m2.metric("🔴 Exited Stocks", summary.get("exited_count", 0))
        m3.metric("🔼 Increased Stakes", summary.get("increased_count", 0))
        m4.metric("🔽 Decreased Stakes", summary.get("decreased_count", 0))
        m5.metric("⏸️ Unchanged", summary.get("unchanged_count", 0))

        st.markdown("---")

        # Top Allocation Adjustments
        st.markdown("##### Top Allocation Adjustments (Percentage Points Shift)")
        adj_df = changes_df[changes_df["Status"].isin(["NEW ENTRY", "EXITED", "INCREASED", "DECREASED"])].copy()
        if not adj_df.empty:
            adj_df = adj_df.sort_values("Change (% pts)", ascending=True)
            if HAS_PLOTLY:
                fig_delta = px.bar(
                    adj_df,
                    x="Change (% pts)",
                    y="Company",
                    orientation="h",
                    color="Status",
                    color_discrete_map={
                        "NEW ENTRY": "#10B981",
                        "INCREASED": "#3B82F6",
                        "DECREASED": "#F59E0B",
                        "EXITED": "#EF4444"
                    },
                    height=400
                )
                fig_delta.update_layout(margin=dict(t=20, b=20, l=20, r=20))
                st.plotly_chart(fig_delta, use_container_width=True)
            else:
                st.bar_chart(adj_df.set_index("Company")["Change (% pts)"])

        # Rebalancing Table
        st.markdown("##### Full Rebalancing Audit Trail")
        st.dataframe(changes_df, use_container_width=True)

        # AI Explanation of Changes
        st.markdown("---")
        st.markdown("##### 🤖 Automated AI Strategy Explanation")
        if st.button("Generate Portfolio Strategy Explanation", key="btn_explain_changes"):
            with st.spinner("Analyzing portfolio shifts..."):
                narrative = explain_portfolio_changes(
                    selected_scheme_hist, prev_d, curr_d, changes_df, summary, api_key=api_key_input
                )
                st.markdown(narrative)

# =============================================================================
# TAB 5: NAV PERFORMANCE ANALYSIS
# =============================================================================
with tabs[4]:
    st.subheader("Historical NAV Performance & Risk Metrics")
    st.markdown("Calculate historical returns, annualized volatility, Sharpe ratio, Sortino ratio, and drawdowns.")

    schemes = get_schemes()
    selected_schemes_nav = st.multiselect(
        "Select Schemes for Performance Comparison",
        options=schemes,
        default=schemes[:min(2, len(schemes))],
        key="nav_schemes"
    )

    if selected_schemes_nav:
        perf_data = []
        nav_series_list = []

        for s in selected_schemes_nav:
            nav_df = fetch_nav_history(s)
            if not nav_df.empty:
                metrics = calculate_nav_performance_metrics(nav_df)
                metrics["Scheme Name"] = s
                perf_data.append(metrics)

                nav_sub = nav_df.copy()
                base_nav = nav_sub["nav"].iloc[0]
                nav_sub["Normalized NAV (Base 100)"] = (nav_sub["nav"] / base_nav) * 100.0
                nav_sub["Scheme"] = s
                nav_series_list.append(nav_sub)

        if perf_data:
            st.markdown("##### Historical Return & Risk Metrics Table")
            perf_df = pd.DataFrame(perf_data)[[
                "Scheme Name", "latest_nav", "return_1m", "return_3m", "return_6m", "return_1y",
                "cagr_3y", "annualized_volatility", "sharpe_ratio", "calmar_ratio", "max_drawdown"
            ]].rename(columns={
                "latest_nav": "Latest NAV (₹)",
                "return_1m": "1M Return (%)",
                "return_3m": "3M Return (%)",
                "return_6m": "6M Return (%)",
                "return_1y": "1Y Return (%)",
                "cagr_3y": "3Y CAGR (%)",
                "annualized_volatility": "Volatility (%)",
                "sharpe_ratio": "Sharpe Ratio",
                "calmar_ratio": "Calmar Ratio",
                "max_drawdown": "Max Drawdown (%)"
            })
            st.dataframe(perf_df, use_container_width=True)

            # Performance Growth Chart
            st.markdown("##### Historical NAV Trajectory (Normalized Base = 100)")
            combined_nav = pd.concat(nav_series_list)
            if HAS_PLOTLY:
                fig_nav = px.line(
                    combined_nav,
                    x="date",
                    y="Normalized NAV (Base 100)",
                    color="Scheme",
                    labels={"date": "Date", "Normalized NAV (Base 100)": "Relative Growth Index (Base=100)"},
                    height=420
                )
                fig_nav.update_layout(margin=dict(t=20, b=20, l=20, r=20), hovermode="x unified")
                st.plotly_chart(fig_nav, use_container_width=True)
            else:
                piv_nav = combined_nav.pivot_table(index="date", columns="Scheme", values="Normalized NAV (Base 100)")
                st.line_chart(piv_nav)

# =============================================================================
# TAB 6: AI PORTFOLIO ASSISTANT
# =============================================================================
with tabs[5]:
    st.subheader("AI Portfolio Assistant & Grounded Q&A")
    st.markdown("Ask natural language questions about holdings, sector tilts, portfolio overlap, or rebalancing strategy.")

    ai_schemes = get_schemes()
    col_ai1, col_ai2 = st.columns([2, 1])
    with col_ai1:
        target_ai_scheme = st.selectbox("Select Context Scheme", ai_schemes, key="ai_ctx_scheme")
    with col_ai2:
        target_ai_date = st.selectbox("Select Context Period", get_reporting_periods(target_ai_scheme), key="ai_ctx_date")

    ctx_holdings = get_portfolio_holdings(target_ai_scheme, target_ai_date)

    # Preset quick prompt buttons
    st.markdown("###### Suggested Questions:")
    qp_cols = st.columns(4)
    q1 = qp_cols[0].button("Top 5 Conviction Bets?")
    q2 = qp_cols[1].button("Sector Concentration Risk?")
    q3 = qp_cols[2].button("Cash vs Equity Allocation?")
    q4 = qp_cols[3].button("Summarize Fund Strategy")

    default_prompt = ""
    if q1:
        default_prompt = f"What are the top 5 highest weighted holdings in {target_ai_scheme} and what is their combined weight?"
    elif q2:
        default_prompt = f"Analyze the sector concentration risk of {target_ai_scheme}. Which sectors dominate?"
    elif q3:
        default_prompt = f"What is the cash allocation versus equity exposure in {target_ai_scheme}?"
    elif q4:
        default_prompt = f"Provide an executive summary of {target_ai_scheme}'s investment strategy based on these holdings."

    user_query = st.text_input("Enter your question about this portfolio:", value=default_prompt)

    if user_query:
        with st.spinner("AI Assistant is analyzing portfolio data..."):
            ans = answer_portfolio_question(user_query, ctx_holdings, target_ai_scheme, target_ai_date, api_key=api_key_input)
            st.markdown(ans)

# =============================================================================
# TAB 7: MANUAL VS AI EVALUATION BENCHMARK
# =============================================================================
with tabs[6]:
    st.subheader("Manual vs. AI-Powered Evaluation Benchmark")
    st.markdown("Quantitative assessment of data extraction speed, accuracy, error rates, and human labor reduction.")

    gt_choice = st.selectbox(
        "Select Ground Truth Benchmark Test Set",
        ["WhiteOak Capital Pharma and Healthcare Fund (July 2026)", "HDFC Top 100 Fund (July 2026)"]
    )

    if "WhiteOak" in gt_choice:
        test_scheme = "WhiteOak Capital Pharma and Healthcare Fund"
        test_date = "31-07-2026"
        gt_data = GROUND_TRUTH_WHITEOAK_JULY_2026
    else:
        test_scheme = "HDFC Top 100 Fund"
        test_date = "31-07-2026"
        gt_data = GROUND_TRUTH_HDFC_JULY_2026

    col_bench1, col_bench2 = st.columns([1, 1])
    with col_bench1:
        manual_time_input = st.slider("Estimated Manual Entry Time (seconds)", min_value=300, max_value=2400, value=1200, step=60, help="Typical time required for human data entry and double-checking")
    with col_bench2:
        ai_time_input = st.slider("Observed AI Extraction Time (seconds)", min_value=2.0, max_value=30.0, value=8.5, step=0.5)

    if st.button("Run Quantitative Evaluation Benchmark", type="primary"):
        test_df = get_portfolio_holdings(test_scheme, test_date)
        comp_df, eval_metrics = run_evaluation(
            test_df.to_dict("records"),
            gt_data,
            manual_time_sec=float(manual_time_input),
            ai_time_sec=float(ai_time_input)
        )

        st.markdown("---")
        # Metric Cards
        b1, b2, b3, b4 = st.columns(4)
        b1.metric("Extraction Speedup", f"{eval_metrics['speedup_factor']}x", f"{round(eval_metrics['time_saved_pct'], 1)}% time saved")
        b2.metric("Weight Accuracy", f"{eval_metrics['weight_accuracy_pct']}%", f"{eval_metrics['accurate_holdings']}/{eval_metrics['total_ground_truth']} verified")
        b3.metric("Holding Recall", f"{eval_metrics['holding_recall_pct']}%", f"{eval_metrics['matched_holdings']} matched")
        b4.metric("Human Fixes Needed", f"{eval_metrics['human_corrections_required']} items", f"~{int(eval_metrics['estimated_correction_time_sec'])}s review")

        # Visualization
        ch_ev1, ch_ev2 = st.columns(2)
        with ch_ev1:
            st.markdown("##### Processing Time Comparison (Seconds)")
            time_comp_df = pd.DataFrame({
                "Method": ["Manual Data Entry", "AI-Powered System"],
                "Time (Seconds)": [eval_metrics["manual_time_sec"], eval_metrics["ai_time_sec"] + eval_metrics["estimated_correction_time_sec"]]
            })
            if HAS_PLOTLY:
                fig_time = px.bar(
                    time_comp_df,
                    x="Method",
                    y="Time (Seconds)",
                    color="Method",
                    color_discrete_sequence=["#EF4444", "#10B981"],
                    text="Time (Seconds)"
                )
                fig_time.update_layout(showlegend=False, height=300, margin=dict(t=20, b=20, l=20, r=20))
                st.plotly_chart(fig_time, use_container_width=True)
            else:
                st.bar_chart(time_comp_df.set_index("Method")["Time (Seconds)"])

        with ch_ev2:
            st.markdown("##### Accuracy & Error Distribution")
            err_df = pd.DataFrame({
                "Category": ["Accurate Holdings", "Weight Drift / Tolerance Exceeded", "Omissions", "Cash / Other Entries"],
                "Count": [
                    eval_metrics["accurate_holdings"],
                    eval_metrics["total_ground_truth"] - eval_metrics["accurate_holdings"],
                    eval_metrics["omissions_count"],
                    eval_metrics["hallucinations_count"]
                ]
            })
            if HAS_PLOTLY:
                fig_err = px.pie(
                    err_df,
                    names="Category",
                    values="Count",
                    hole=0.4,
                    color_discrete_sequence=["#10B981", "#F59E0B", "#EF4444", "#94A3B8"]
                )
                fig_err.update_layout(showlegend=True, height=300, margin=dict(t=20, b=20, l=20, r=20))
                st.plotly_chart(fig_err, use_container_width=True)
            else:
                st.dataframe(err_df, use_container_width=True)

        # Ground Truth vs AI Table
        st.markdown("##### Row-by-Row Ground Truth vs. AI Match Audit")
        st.dataframe(comp_df, use_container_width=True)

        # Download Report
        report_csv = comp_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "📥 Download Evaluation Audit CSV",
            data=report_csv,
            file_name="manual_vs_ai_evaluation_report.csv",
            mime="text/csv"
        )

# =============================================================================
# TAB 8: EXTRACT & MANAGE DATA
# =============================================================================
with tabs[7]:
    st.subheader("Fact Sheet PDF Ingestion & Database Centralization")
    st.markdown("Upload AMC mutual fund fact sheet PDFs to automatically parse, standardize, and store them into the centralized SQLite database.")

    uploaded_pdf = st.file_uploader("Upload AMC Monthly Fact Sheet (PDF)", type=["pdf"])
    page_target = st.text_input("Specific 1-indexed page(s) to extract (e.g., 14 or 12,13) — leave blank for auto-scan:", "")

    if uploaded_pdf and st.button("Extract and Ingest Portfolio", type="primary"):
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(uploaded_pdf.read())
                tmp_path = tmp.name

            pages = [
                int(p.strip()) - 1
                for p in page_target.split(",")
                if p.strip().isdigit() and int(p.strip()) > 0
            ] or None

            with st.spinner("Extracting portfolio records..."):
                extracted_json, metrics = extract_factsheet(tmp_path, api_key=api_key_input, target_pages=pages)
                save_extracted_portfolio(extracted_json, uploaded_pdf.name)

            st.success(f"Successfully extracted **{extracted_json['scheme_name']}** ({extracted_json['portfolio_date']}) via {metrics['method']} in **{metrics['processing_time_sec']}s**!")

            e1, e2, e3 = st.columns(3)
            e1.metric("Holdings Extracted", metrics["holdings_count"])
            e2.metric("Sum of Weights (%)", f"{metrics['total_weight_sum']}%")
            e3.metric("Auto Validation", "PASSED ✅" if metrics["auto_validated"] else "MANUAL CHECK ⚠️")

            st.dataframe(pd.DataFrame(extracted_json["holdings"]), use_container_width=True)

        except Exception as e:
            st.error(f"Extraction error: {str(e)}")
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)

    st.markdown("---")
    st.subheader("Centralized SQLite Database View")
    all_stored_df = load_all_portfolio_data()
    if not all_stored_df.empty:
        st.dataframe(all_stored_df, use_container_width=True)
        csv_bytes = all_stored_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Master Portfolio Database (CSV)",
            data=csv_bytes,
            file_name="master_mutual_fund_database.csv",
            mime="text/csv"
        )
    else:
        st.info("No records stored in the database.")

# =============================================================================
# TAB 9: PROJECT REPORT & VIT FF-180 SYNOPSIS
# =============================================================================
with tabs[8]:
    st.subheader("Academic Project Registration & Progress Review")
    st.caption("Vishwakarma Institute of Technology, Pune | FF No. 180")

    st.markdown("""
### **Title: AI-Powered Mutual Fund Portfolio Intelligence and Performance Analysis System**
**Department**: Artificial Intelligence and Data Science  
**Academic Year**: 2026-27 | **Semester**: 5 | **Group No**: TY_C_15  
**Project Area**: FinTech + Data Analytics + AI  

---

#### 👥 Group Members
1. **Pranav Vyankatesh Jagdale** (Roll No: 03 | PRN: 12410439) - `pranav.jagdale24@vit.edu`
2. **Shreya Bharat Jagdale** (Roll No: 04 | PRN: 12413312) - `shreya.jagdale24@vit.edu`
3. **Dakshaja Dattatray Joshi** (Roll No: 18 | PRN: 12410557) - `dakshaja.joshi24@vit.edu`
4. **Supriya Rohidas Joshi** (Roll No: 19 | PRN: 12410122) - `supriya.joshi24@vit.edu`

**Internal Guide**: Prof. Ganesh Shankar Ubale (`ganesh.ubale@vit.edu`)  
**Project Coordinator**: Prof. Prranali Jadhav  
**Head of Department**: Dr. Shital Dongre  
""")
