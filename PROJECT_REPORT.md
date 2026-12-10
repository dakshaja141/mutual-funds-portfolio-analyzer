# AI-Powered Mutual Fund Portfolio Intelligence and Performance Analysis System
**Academic Year**: 2026–27 | **Semester**: 5  
**Department**: Department of Artificial Intelligence and Data Science  
**Institution**: Vishwakarma Institute of Technology (VIT), Pune  
**Project Group No.**: `TY_C_15` (FF No. 180)  
**Project Area**: FinTech + Data Analytics + Artificial Intelligence  

---

## 👥 Project Team & Guide
- **Pranav Vyankatesh Jagdale** (Roll No: 03 | PRN: 12410439) - `pranav.jagdale24@vit.edu`
- **Shreya Bharat Jagdale** (Roll No: 04 | PRN: 12413312) - `shreya.jagdale24@vit.edu`
- **Dakshaja Dattatray Joshi** (Roll No: 18 | PRN: 12410557) - `dakshaja.joshi24@vit.edu`
- **Supriya Rohidas Joshi** (Roll No: 19 | PRN: 12410122) - `supriya.joshi24@vit.edu`
- **Internal Guide**: Prof. Ganesh Shankar Ubale (`ganesh.ubale@vit.edu`)
- **Project Coordinator**: Prof. Prranali Jadhav
- **Head of Department**: Dr. Shital Dongre

---

## 🚀 Quick Start Guide

### 1. Launch the React Web Application
From the project directory, run:
```powershell
.\run.bat
```
This starts the FastAPI backend and React dashboard. Open `http://localhost:5173` after both services start. The backend API is available at `http://localhost:8000/docs`.

### 2. Run the Test Suites
From the project directory:
```powershell
python -m pytest tests/test_mf_analyzer.py backend/tests/test_api.py -v
npm.cmd --prefix frontend run build
```

---

## 📦 System Architecture & Features Implemented

1. **Portfolio Comparison**:
   - Multi-scheme side-by-side comparison across 2 to 4 funds.
   - Asset allocation breakdown (% Equity, % Debt, % Cash, % Foreign Equity).
   - Sector allocation comparison and Herfindahl-Hirschman Index (HHI) concentration score.

2. **Portfolio Overlap Detection**:
   - Calculates overlap percentage: $\sum \min(W_A, W_B)$.
   - Identifies common holdings and unique positions in Fund A and Fund B.
   - Sector-wise overlap contribution analysis.

3. **Historical Change Detection**:
   - Detects month-over-month changes (e.g., July 2026 vs. August 2026).
   - Categorizes stocks into `NEW ENTRY`, `EXITED`, `INCREASED`, `DECREASED`, and `UNCHANGED`.
   - Visualizes allocation adjustments and net sector shifts.

4. **Performance Analysis (NAV)**:
   - Live integration with AMFI / `api.mfapi.in` plus offline historical series fallback.
   - Calculates 1M, 3M, 6M, 1Y returns, 3Y CAGR, annualized volatility, Sharpe ratio, and Maximum Drawdown.
   - Interactive rebased-to-100 NAV growth chart.

5. **AI Assistant**:
   - Grounded portfolio change explanations and investment strategy briefings.
   - Interactive Q&A responding to user queries based strictly on database holdings.
   - Dual-mode: Google Gemini API support + intelligent local offline NLP engine.

6. **Manual vs. AI Evaluation**:
   - Benchmarks manual entry (1,200s) vs. AI extraction (8.5s) $\to$ **141.2x speedup** and **97.6% time saved**.
   - Holding recall and weight accuracy validated at **100%** against ground truth data.

7. **Data Ingestion & Management**:
   - PDF Fact Sheet extraction with Gemini API and PyMuPDF heuristics fallback.
   - Centralized SQLite database (`mf_data.db`) storing data according to VIT FF-180 specifications.
   - Full CSV export matching Google Sheets headers.
