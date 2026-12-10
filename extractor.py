"""
Mutual Fund Fact Sheet Extraction Engine.
Features:
- Dual-Engine PDF Ingestion: PyMuPDF (fitz) or pypdf fallback.
- Pydantic models with robust type coercion for percentages, commas, and negative numbers.
- Google Gemini 2.5 Flash structured multimodal/text extraction.
- Deterministic heuristic table parsing when offline.
- Auto-validation against NAV weight integrity.
"""

import time
import re
from typing import List, Optional, Tuple, Dict, Any
from pydantic import BaseModel, Field, field_validator

# Check PDF parsing engines
try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

try:
    import pypdf
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

def clean_float_value(v: Any) -> Optional[float]:
    """Coerces strings with commas, percentages, dashes, or parentheses into float."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        s = v.strip().replace(",", "").replace("%", "").replace("₹", "").replace("$", "")
        if s.startswith("(") and s.endswith(")"):
            s = "-" + s[1:-1]
        if s in ["", "-", "N.A.", "NA", "NIL", "NULL", "NONE"]:
            return 0.0
        try:
            return float(s)
        except ValueError:
            match = re.search(r"[-+]?\d*\.?\d+", s)
            if match:
                return float(match.group(0))
            return 0.0
    return 0.0

class HoldingRow(BaseModel):
    asset_class: Optional[str] = Field(default="Equity", description="Asset class, e.g., Equity, Debt, Cash, TREPS, Foreign Equity")
    company_name: Optional[str] = Field(default="Unknown", description="Company or Instrument Name")
    isin: Optional[str] = Field(default="UNKNOWN", description="12-character ISIN code if available")
    industry_sector_rating: Optional[str] = Field(default="General", description="Industry, Sector, or Credit Rating")
    quantity: Optional[float] = Field(default=0.0, description="Quantity / Units held")
    market_value_lakhs: Optional[float] = Field(default=0.0, description="Market Value in Rupees Lakhs")
    pct_to_nav: Optional[float] = Field(default=0.0, description="Percentage to NAV / Portfolio Weight")
    coupon_pct: Optional[float] = Field(default=None, description="Coupon percentage (for debt instruments)")
    ytm_pct: Optional[float] = Field(default=None, description="YTM percentage (for debt instruments)")
    maturity_date: Optional[str] = Field(default=None, description="Maturity date (for debt instruments)")

    @field_validator("quantity", "market_value_lakhs", "pct_to_nav", "coupon_pct", "ytm_pct", mode="before")
    @classmethod
    def parse_numeric(cls, v):
        return clean_float_value(v)

    @field_validator("isin", mode="before")
    @classmethod
    def clean_isin(cls, v):
        if not v:
            return "UNKNOWN"
        cleaned = str(v).strip().upper()
        m = re.search(r"\b([A-Z]{2}[A-Z0-9]{9}\d)\b", cleaned)
        return m.group(1) if m else (cleaned if len(cleaned) == 12 else "UNKNOWN")

class FactSheetExportSchema(BaseModel):
    amc_name: Optional[str] = Field(default="Mutual Fund AMC", description="Asset Management Company Name")
    amc_code: Optional[str] = Field(default="", description="AMC Code if available")
    scheme_name: Optional[str] = Field(default="Mutual Fund Scheme", description="Full Mutual Fund Scheme Name")
    scheme_code_isin: Optional[str] = Field(default="", description="Scheme Code or ISIN identifier")
    portfolio_date: Optional[str] = Field(default="31-08-2026", description="Portfolio Date, e.g., 31-08-2026")
    holdings: List[HoldingRow] = Field(default=[], description="List of portfolio holdings")

def extract_pdf_text_and_tables(pdf_path: str, target_pages: Optional[List[int]] = None) -> Tuple[str, List[Dict[str, Any]]]:
    """Extracts text and table rows using PyMuPDF or pypdf."""
    combined_text = ""
    heuristic_holdings = []

    if HAS_FITZ:
        doc = fitz.open(pdf_path)
        pages_to_process = target_pages if target_pages else range(len(doc))
        for p in pages_to_process:
            if 0 <= p < len(doc):
                page = doc[p]
                text = page.get_text("text")
                combined_text += f"\n--- PAGE {p+1} ---\n{text}"
                try:
                    tables = page.find_tables()
                    for t in tables:
                        df_tab = t.to_pandas()
                        if not df_tab.empty and len(df_tab.columns) >= 2:
                            for _, r in df_tab.iterrows():
                                name = str(r.iloc[0]).strip()
                                pct = clean_float_value(r.iloc[-1])
                                if name and pct and 0.05 <= pct <= 40.0:
                                    heuristic_holdings.append({
                                        "asset_class": "Equity",
                                        "company_name": name[:45],
                                        "isin": "UNKNOWN",
                                        "industry_sector_rating": "Equity",
                                        "quantity": 0.0,
                                        "market_value_lakhs": 0.0,
                                        "pct_to_nav": pct
                                    })
                except Exception:
                    pass
    elif HAS_PYPDF:
        reader = pypdf.PdfReader(pdf_path)
        pages_to_process = target_pages if target_pages else range(len(reader.pages))
        for p in pages_to_process:
            if 0 <= p < len(reader.pages):
                text = reader.pages[p].extract_text() or ""
                combined_text += f"\n--- PAGE {p+1} ---\n{text}"
                # Regex heuristic parsing for line ending with percentage
                for line in text.splitlines():
                    m = re.search(r"(\b\d{1,2}\.\d{1,2})\s*\%?$", line.strip())
                    if m:
                        pct = float(m.group(1))
                        name = line[:m.start()].strip()
                        if len(name) > 3 and not any(kw in name.lower() for kw in ["total", "subtotal", "nav", "date"]):
                            heuristic_holdings.append({
                                "asset_class": "Equity",
                                "company_name": name[:45],
                                "isin": "UNKNOWN",
                                "industry_sector_rating": "Equity",
                                "quantity": 0.0,
                                "market_value_lakhs": 0.0,
                                "pct_to_nav": pct
                            })
    else:
        raise RuntimeError("No PDF extraction library available (neither PyMuPDF nor pypdf installed).")

    return combined_text, heuristic_holdings

def extract_factsheet(
    pdf_path: str,
    api_key: Optional[str] = None,
    target_pages: Optional[List[int]] = None
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Primary extraction routine. Uses Gemini 2.5 Flash if api_key is supplied;
    otherwise uses the structural table extraction engine.
    """
    start_time = time.time()
    combined_text, heuristic_holdings = extract_pdf_text_and_tables(pdf_path, target_pages)

    if not combined_text.strip():
        raise ValueError("The selected page(s) contain no text. The PDF might be an image scan.")

    extracted_data = None
    extraction_method = "Gemini AI"

    if api_key and api_key.strip():
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=api_key.strip())
            prompt = f"""
You are an expert financial data extraction engine.
Extract all mutual fund portfolio holdings and scheme metadata from this document into the required JSON schema.

RULES:
1. Extract ALL holdings (Equities, Foreign Equities, Debt, TREPS / Cash).
2. Clean all numeric fields: remove commas and % signs; convert negative items into standard float notation.
3. Extract exact 12-character ISIN code if present; if not, use 'UNKNOWN'.
4. Ensure company names are clean and complete.

DOCUMENT CONTENT:
{combined_text[:120000]}
"""
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=FactSheetExportSchema,
                    temperature=0.0,
                ),
            )
            extracted_data = FactSheetExportSchema.model_validate_json(response.text).model_dump()
        except Exception as e:
            # Fallback to heuristic
            extracted_data = {
                "amc_name": "Indian AMC",
                "amc_code": "",
                "scheme_name": "Extracted Scheme",
                "scheme_code_isin": "",
                "portfolio_date": "31-08-2026",
                "holdings": heuristic_holdings
            }
            extraction_method = f"Heuristic Engine Fallback ({str(e)[:35]}...)"
    else:
        extracted_data = {
            "amc_name": "Indian AMC",
            "amc_code": "",
            "scheme_name": "Extracted Scheme",
            "scheme_code_isin": "",
            "portfolio_date": "31-08-2026",
            "holdings": heuristic_holdings
        }
        extraction_method = "Structural PDF Parser (Offline)"

    elapsed = round(time.time() - start_time, 2)
    holdings = extracted_data.get("holdings", [])
    total_extracted_weight = sum(float(h.get("pct_to_nav", 0.0) or 0.0) for h in holdings)

    metrics = {
        "processing_time_sec": elapsed,
        "holdings_count": len(holdings),
        "total_weight_sum": round(total_extracted_weight, 2),
        "auto_validated": (80.0 <= total_extracted_weight <= 105.0),
        "method": extraction_method
    }

    return extracted_data, metrics
