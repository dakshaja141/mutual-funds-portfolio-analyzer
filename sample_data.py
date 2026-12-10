"""
Sample Mutual Fund Portfolio Dataset Generator for Testing & Academic Demonstration
Conforms to the standardized schema defined in VIT FF No. 180:
AMC Name, AMC Code, Scheme Name, Scheme Code / ISIN, Portfolio Date,
Asset Class, Company/Instrument Name, ISIN, Industry/Sector/Rating,
Quantity, Market Value (₹ Lakhs), % NAV, Coupon, YTM, Maturity Date.
"""

from database import save_extracted_portfolio, get_connection

SAMPLE_DATASETS = [
    # ---------------------------------------------------------
    # 1. HDFC TOP 100 FUND - 31-07-2026
    # ---------------------------------------------------------
    {
        "amc_name": "HDFC Mutual Fund",
        "amc_code": "HDFCMF",
        "scheme_name": "HDFC Top 100 Fund",
        "scheme_code_isin": "INF179K01BE2",
        "portfolio_date": "31-07-2026",
        "holdings": [
            {"asset_class": "Equity", "company_name": "HDFC Bank Limited", "isin": "INE040A01034", "industry_sector_rating": "Financial Services", "quantity": 18500000, "market_value_lakhs": 298500.0, "pct_to_nav": 9.85},
            {"asset_class": "Equity", "company_name": "ICICI Bank Limited", "isin": "INE090A01021", "industry_sector_rating": "Financial Services", "quantity": 21000000, "market_value_lakhs": 252000.0, "pct_to_nav": 8.32},
            {"asset_class": "Equity", "company_name": "Reliance Industries Limited", "isin": "INE002A01018", "industry_sector_rating": "Oil Gas & Consumable Fuels", "quantity": 7800000, "market_value_lakhs": 234000.0, "pct_to_nav": 7.72},
            {"asset_class": "Equity", "company_name": "Infosys Limited", "isin": "INE009A01021", "industry_sector_rating": "Information Technology", "quantity": 12500000, "market_value_lakhs": 206250.0, "pct_to_nav": 6.81},
            {"asset_class": "Equity", "company_name": "Larsen & Toubro Limited", "isin": "INE018A01030", "industry_sector_rating": "Construction", "quantity": 4200000, "market_value_lakhs": 151200.0, "pct_to_nav": 4.99},
            {"asset_class": "Equity", "company_name": "Tata Consultancy Services Limited", "isin": "INE467B01029", "industry_sector_rating": "Information Technology", "quantity": 3400000, "market_value_lakhs": 139400.0, "pct_to_nav": 4.60},
            {"asset_class": "Equity", "company_name": "ITC Limited", "isin": "INE154A01025", "industry_sector_rating": "Fast Moving Consumer Goods", "quantity": 28000000, "market_value_lakhs": 137200.0, "pct_to_nav": 4.53},
            {"asset_class": "Equity", "company_name": "Bharti Airtel Limited", "isin": "INE397D01024", "industry_sector_rating": "Telecommunication", "quantity": 8900000, "market_value_lakhs": 129050.0, "pct_to_nav": 4.26},
            {"asset_class": "Equity", "company_name": "Axis Bank Limited", "isin": "INE238A01034", "industry_sector_rating": "Financial Services", "quantity": 10500000, "market_value_lakhs": 126000.0, "pct_to_nav": 4.16},
            {"asset_class": "Equity", "company_name": "State Bank of India", "isin": "INE062A01020", "industry_sector_rating": "Financial Services", "quantity": 14000000, "market_value_lakhs": 119000.0, "pct_to_nav": 3.93},
            {"asset_class": "Equity", "company_name": "Kotak Mahindra Bank Limited", "isin": "INE237A01028", "industry_sector_rating": "Financial Services", "quantity": 6200000, "market_value_lakhs": 111600.0, "pct_to_nav": 3.68},
            {"asset_class": "Equity", "company_name": "Mahindra & Mahindra Limited", "isin": "INE101A01026", "industry_sector_rating": "Automobile and Auto Components", "quantity": 3800000, "market_value_lakhs": 106400.0, "pct_to_nav": 3.51},
            {"asset_class": "Equity", "company_name": "Sun Pharmaceutical Industries Limited", "isin": "INE044A01036", "industry_sector_rating": "Healthcare", "quantity": 5500000, "market_value_lakhs": 93500.0, "pct_to_nav": 3.09},
            {"asset_class": "Equity", "company_name": "NTPC Limited", "isin": "INE733E01010", "industry_sector_rating": "Power", "quantity": 22000000, "market_value_lakhs": 88000.0, "pct_to_nav": 2.90},
            {"asset_class": "Equity", "company_name": "Titan Company Limited", "isin": "INE280A01028", "industry_sector_rating": "Consumer Durables", "quantity": 2200000, "market_value_lakhs": 77000.0, "pct_to_nav": 2.54},
            {"asset_class": "Equity", "company_name": "Tata Motors Limited", "isin": "INE155A01022", "industry_sector_rating": "Automobile and Auto Components", "quantity": 7200000, "market_value_lakhs": 72000.0, "pct_to_nav": 2.38},
            {"asset_class": "Equity", "company_name": "Wipro Limited", "isin": "INE075A01022", "industry_sector_rating": "Information Technology", "quantity": 11000000, "market_value_lakhs": 55000.0, "pct_to_nav": 1.82},
            {"asset_class": "Equity", "company_name": "Power Grid Corporation of India Limited", "isin": "INE752E01010", "industry_sector_rating": "Power", "quantity": 16000000, "market_value_lakhs": 51200.0, "pct_to_nav": 1.69},
            {"asset_class": "Equity", "company_name": "Tech Mahindra Limited", "isin": "INE669C01036", "industry_sector_rating": "Information Technology", "quantity": 3100000, "market_value_lakhs": 46500.0, "pct_to_nav": 1.53},
            {"asset_class": "Cash & Cash Equivalents", "company_name": "TREPS / Reverse Repo & Net Current Assets", "isin": "UNKNOWN", "industry_sector_rating": "Sovereign / Cash", "quantity": 1, "market_value_lakhs": 317800.0, "pct_to_nav": 10.50}
        ]
    },

    # ---------------------------------------------------------
    # 2. HDFC TOP 100 FUND - 31-08-2026 (Historical Changes)
    # ---------------------------------------------------------
    {
        "amc_name": "HDFC Mutual Fund",
        "amc_code": "HDFCMF",
        "scheme_name": "HDFC Top 100 Fund",
        "scheme_code_isin": "INF179K01BE2",
        "portfolio_date": "31-08-2026",
        "holdings": [
            {"asset_class": "Equity", "company_name": "HDFC Bank Limited", "isin": "INE040A01034", "industry_sector_rating": "Financial Services", "quantity": 19200000, "market_value_lakhs": 316800.0, "pct_to_nav": 10.22}, # Increased
            {"asset_class": "Equity", "company_name": "ICICI Bank Limited", "isin": "INE090A01021", "industry_sector_rating": "Financial Services", "quantity": 21500000, "market_value_lakhs": 262300.0, "pct_to_nav": 8.46}, # Increased
            {"asset_class": "Equity", "company_name": "Reliance Industries Limited", "isin": "INE002A01018", "industry_sector_rating": "Oil Gas & Consumable Fuels", "quantity": 7200000, "market_value_lakhs": 219600.0, "pct_to_nav": 7.08}, # Decreased
            {"asset_class": "Equity", "company_name": "Infosys Limited", "isin": "INE009A01021", "industry_sector_rating": "Information Technology", "quantity": 13200000, "market_value_lakhs": 224400.0, "pct_to_nav": 7.24}, # Increased
            {"asset_class": "Equity", "company_name": "Larsen & Toubro Limited", "isin": "INE018A01030", "industry_sector_rating": "Construction", "quantity": 4200000, "market_value_lakhs": 155400.0, "pct_to_nav": 5.01}, # Unchanged
            {"asset_class": "Equity", "company_name": "Tata Consultancy Services Limited", "isin": "INE467B01029", "industry_sector_rating": "Information Technology", "quantity": 3400000, "market_value_lakhs": 142800.0, "pct_to_nav": 4.61}, # Unchanged
            {"asset_class": "Equity", "company_name": "ITC Limited", "isin": "INE154A01025", "industry_sector_rating": "Fast Moving Consumer Goods", "quantity": 25000000, "market_value_lakhs": 125000.0, "pct_to_nav": 4.03}, # Decreased
            {"asset_class": "Equity", "company_name": "Bharti Airtel Limited", "isin": "INE397D01024", "industry_sector_rating": "Telecommunication", "quantity": 9600000, "market_value_lakhs": 144000.0, "pct_to_nav": 4.65}, # Increased
            {"asset_class": "Equity", "company_name": "Axis Bank Limited", "isin": "INE238A01034", "industry_sector_rating": "Financial Services", "quantity": 10500000, "market_value_lakhs": 128100.0, "pct_to_nav": 4.13}, # Unchanged
            {"asset_class": "Equity", "company_name": "State Bank of India", "isin": "INE062A01020", "industry_sector_rating": "Financial Services", "quantity": 13000000, "market_value_lakhs": 113100.0, "pct_to_nav": 3.65}, # Decreased
            {"asset_class": "Equity", "company_name": "Kotak Mahindra Bank Limited", "isin": "INE237A01028", "industry_sector_rating": "Financial Services", "quantity": 6200000, "market_value_lakhs": 114700.0, "pct_to_nav": 3.70}, # Unchanged
            {"asset_class": "Equity", "company_name": "Mahindra & Mahindra Limited", "isin": "INE101A01026", "industry_sector_rating": "Automobile and Auto Components", "quantity": 4100000, "market_value_lakhs": 118900.0, "pct_to_nav": 3.84}, # Increased
            {"asset_class": "Equity", "company_name": "Sun Pharmaceutical Industries Limited", "isin": "INE044A01036", "industry_sector_rating": "Healthcare", "quantity": 5500000, "market_value_lakhs": 96250.0, "pct_to_nav": 3.10}, # Unchanged
            {"asset_class": "Equity", "company_name": "NTPC Limited", "isin": "INE733E01010", "industry_sector_rating": "Power", "quantity": 22000000, "market_value_lakhs": 89100.0, "pct_to_nav": 2.87}, # Unchanged
            {"asset_class": "Equity", "company_name": "Titan Company Limited", "isin": "INE280A01028", "industry_sector_rating": "Consumer Durables", "quantity": 2200000, "market_value_lakhs": 79200.0, "pct_to_nav": 2.55}, # Unchanged
            {"asset_class": "Equity", "company_name": "Tata Motors Limited", "isin": "INE155A01022", "industry_sector_rating": "Automobile and Auto Components", "quantity": 7800000, "market_value_lakhs": 81900.0, "pct_to_nav": 2.64}, # Increased
            {"asset_class": "Equity", "company_name": "Bajaj Finance Limited", "isin": "INE296A01024", "industry_sector_rating": "Financial Services", "quantity": 1100000, "market_value_lakhs": 77000.0, "pct_to_nav": 2.48}, # NEW ENTRY
            {"asset_class": "Equity", "company_name": "Zomato Limited", "isin": "INE758T01015", "industry_sector_rating": "Consumer Services", "quantity": 30000000, "market_value_lakhs": 66000.0, "pct_to_nav": 2.13}, # NEW ENTRY
            {"asset_class": "Equity", "company_name": "Power Grid Corporation of India Limited", "isin": "INE752E01010", "industry_sector_rating": "Power", "quantity": 14000000, "market_value_lakhs": 46200.0, "pct_to_nav": 1.49}, # Decreased
            # Wipro Limited & Tech Mahindra EXITED
            {"asset_class": "Cash & Cash Equivalents", "company_name": "TREPS / Reverse Repo & Net Current Assets", "isin": "UNKNOWN", "industry_sector_rating": "Sovereign / Cash", "quantity": 1, "market_value_lakhs": 241100.0, "pct_to_nav": 7.78}
        ]
    },

    # ---------------------------------------------------------
    # 3. ICICI PRUDENTIAL BLUECHIP FUND - 31-08-2026
    # ---------------------------------------------------------
    {
        "amc_name": "ICICI Prudential Mutual Fund",
        "amc_code": "ICICIPRU",
        "scheme_name": "ICICI Prudential Bluechip Fund",
        "scheme_code_isin": "INF109K01198",
        "portfolio_date": "31-08-2026",
        "holdings": [
            {"asset_class": "Equity", "company_name": "ICICI Bank Limited", "isin": "INE090A01021", "industry_sector_rating": "Financial Services", "quantity": 42000000, "market_value_lakhs": 512400.0, "pct_to_nav": 9.15},
            {"asset_class": "Equity", "company_name": "Reliance Industries Limited", "isin": "INE002A01018", "industry_sector_rating": "Oil Gas & Consumable Fuels", "quantity": 16500000, "market_value_lakhs": 503250.0, "pct_to_nav": 8.98},
            {"asset_class": "Equity", "company_name": "HDFC Bank Limited", "isin": "INE040A01034", "industry_sector_rating": "Financial Services", "quantity": 27500000, "market_value_lakhs": 453750.0, "pct_to_nav": 8.10},
            {"asset_class": "Equity", "company_name": "Infosys Limited", "isin": "INE009A01021", "industry_sector_rating": "Information Technology", "quantity": 23000000, "market_value_lakhs": 391000.0, "pct_to_nav": 6.98},
            {"asset_class": "Equity", "company_name": "Larsen & Toubro Limited", "isin": "INE018A01030", "industry_sector_rating": "Construction", "quantity": 10500000, "market_value_lakhs": 388500.0, "pct_to_nav": 6.94},
            {"asset_class": "Equity", "company_name": "Bharti Airtel Limited", "isin": "INE397D01024", "industry_sector_rating": "Telecommunication", "quantity": 24000000, "market_value_lakhs": 360000.0, "pct_to_nav": 6.43},
            {"asset_class": "Equity", "company_name": "Axis Bank Limited", "isin": "INE238A01034", "industry_sector_rating": "Financial Services", "quantity": 22000000, "market_value_lakhs": 268400.0, "pct_to_nav": 4.79},
            {"asset_class": "Equity", "company_name": "Maruti Suzuki India Limited", "isin": "INE585B01010", "industry_sector_rating": "Automobile and Auto Components", "quantity": 2100000, "market_value_lakhs": 252000.0, "pct_to_nav": 4.50},
            {"asset_class": "Equity", "company_name": "State Bank of India", "isin": "INE062A01020", "industry_sector_rating": "Financial Services", "quantity": 26000000, "market_value_lakhs": 226200.0, "pct_to_nav": 4.04},
            {"asset_class": "Equity", "company_name": "Sun Pharmaceutical Industries Limited", "isin": "INE044A01036", "industry_sector_rating": "Healthcare", "quantity": 11500000, "market_value_lakhs": 201250.0, "pct_to_nav": 3.59},
            {"asset_class": "Equity", "company_name": "UltraTech Cement Limited", "isin": "INE481G01011", "industry_sector_rating": "Construction Materials", "quantity": 1700000, "market_value_lakhs": 190400.0, "pct_to_nav": 3.40},
            {"asset_class": "Equity", "company_name": "Tata Steel Limited", "isin": "INE081A01020", "industry_sector_rating": "Metals & Mining", "quantity": 110000000, "market_value_lakhs": 176000.0, "pct_to_nav": 3.14},
            {"asset_class": "Equity", "company_name": "NTPC Limited", "isin": "INE733E01010", "industry_sector_rating": "Power", "quantity": 42000000, "market_value_lakhs": 170100.0, "pct_to_nav": 3.04},
            {"asset_class": "Equity", "company_name": "ITC Limited", "isin": "INE154A01025", "industry_sector_rating": "Fast Moving Consumer Goods", "quantity": 31000000, "market_value_lakhs": 155000.0, "pct_to_nav": 2.77},
            {"asset_class": "Equity", "company_name": "Coal India Limited", "isin": "INE522F01014", "industry_sector_rating": "Oil Gas & Consumable Fuels", "quantity": 28000000, "market_value_lakhs": 140000.0, "pct_to_nav": 2.50},
            {"asset_class": "Equity", "company_name": "Hindustan Unilever Limited", "isin": "INE030A01027", "industry_sector_rating": "Fast Moving Consumer Goods", "quantity": 5200000, "market_value_lakhs": 124800.0, "pct_to_nav": 2.23},
            {"asset_class": "Cash & Cash Equivalents", "company_name": "TREPS / Repo / Net Current Assets", "isin": "UNKNOWN", "industry_sector_rating": "Sovereign / Cash", "quantity": 1, "market_value_lakhs": 549300.0, "pct_to_nav": 9.80}
        ]
    },

    # ---------------------------------------------------------
    # 4. PARAG PARIKH FLEXI CAP FUND - 31-08-2026
    # ---------------------------------------------------------
    {
        "amc_name": "PPFAS Mutual Fund",
        "amc_code": "PPFASMF",
        "scheme_name": "Parag Parikh Flexi Cap Fund",
        "scheme_code_isin": "INF879O01019",
        "portfolio_date": "31-08-2026",
        "holdings": [
            {"asset_class": "Equity", "company_name": "HDFC Bank Limited", "isin": "INE040A01034", "industry_sector_rating": "Financial Services", "quantity": 35000000, "market_value_lakhs": 577500.0, "pct_to_nav": 8.25},
            {"asset_class": "Equity", "company_name": "Bajaj Holdings & Investment Limited", "isin": "INE118A01012", "industry_sector_rating": "Financial Services", "quantity": 5800000, "market_value_lakhs": 504600.0, "pct_to_nav": 7.21},
            {"asset_class": "Equity", "company_name": "Power Grid Corporation of India Limited", "isin": "INE752E01010", "industry_sector_rating": "Power", "quantity": 150000000, "market_value_lakhs": 495000.0, "pct_to_nav": 7.07},
            {"asset_class": "Equity", "company_name": "ITC Limited", "isin": "INE154A01025", "industry_sector_rating": "Fast Moving Consumer Goods", "quantity": 95000000, "market_value_lakhs": 475000.0, "pct_to_nav": 6.79},
            {"asset_class": "Equity", "company_name": "ICICI Bank Limited", "isin": "INE090A01021", "industry_sector_rating": "Financial Services", "quantity": 38000000, "market_value_lakhs": 463600.0, "pct_to_nav": 6.62},
            {"asset_class": "Equity", "company_name": "Coal India Limited", "isin": "INE522F01014", "industry_sector_rating": "Oil Gas & Consumable Fuels", "quantity": 90000000, "market_value_lakhs": 450000.0, "pct_to_nav": 6.43},
            {"asset_class": "Equity", "company_name": "HCL Technologies Limited", "isin": "INE860A01027", "industry_sector_rating": "Information Technology", "quantity": 25000000, "market_value_lakhs": 437500.0, "pct_to_nav": 6.25},
            {"asset_class": "Foreign Equity", "company_name": "Alphabet Inc. (Google)", "isin": "US02079K3059", "industry_sector_rating": "Information Technology", "quantity": 2200000, "market_value_lakhs": 350000.0, "pct_to_nav": 5.00},
            {"asset_class": "Foreign Equity", "company_name": "Microsoft Corporation", "isin": "US5949181045", "industry_sector_rating": "Information Technology", "quantity": 850000, "market_value_lakhs": 315000.0, "pct_to_nav": 4.50},
            {"asset_class": "Foreign Equity", "company_name": "Meta Platforms Inc.", "isin": "US30303M1027", "industry_sector_rating": "Information Technology", "quantity": 650000, "market_value_lakhs": 280000.0, "pct_to_nav": 4.00},
            {"asset_class": "Equity", "company_name": "Maruti Suzuki India Limited", "isin": "INE585B01010", "industry_sector_rating": "Automobile and Auto Components", "quantity": 2200000, "market_value_lakhs": 264000.0, "pct_to_nav": 3.77},
            {"asset_class": "Equity", "company_name": "Axis Bank Limited", "isin": "INE238A01034", "industry_sector_rating": "Financial Services", "quantity": 20000000, "market_value_lakhs": 244000.0, "pct_to_nav": 3.49},
            {"asset_class": "Equity", "company_name": "Sun Pharmaceutical Industries Limited", "isin": "INE044A01036", "industry_sector_rating": "Healthcare", "quantity": 12000000, "market_value_lakhs": 210000.0, "pct_to_nav": 3.00},
            {"asset_class": "Debt / TREPS", "company_name": "Sovereign Treasury Bills / Cash Margin", "isin": "UNKNOWN", "industry_sector_rating": "Sovereign Debt", "quantity": 1, "market_value_lakhs": 1205300.0, "pct_to_nav": 17.22, "ytm_pct": 6.85}
        ]
    },

    # ---------------------------------------------------------
    # 5. WHITEOAK CAPITAL PHARMA & HEALTHCARE FUND - 31-07-2026 & 31-08-2026
    # ---------------------------------------------------------
    {
        "amc_name": "WhiteOak Capital Mutual Fund",
        "amc_code": "WOCMF",
        "scheme_name": "WhiteOak Capital Pharma and Healthcare Fund",
        "scheme_code_isin": "INF0W0K01014",
        "portfolio_date": "31-07-2026",
        "holdings": [
            {"asset_class": "Equity", "company_name": "Sun Pharmaceutical Industries Limited", "isin": "INE044A01036", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 520000, "market_value_lakhs": 9100.0, "pct_to_nav": 8.61},
            {"asset_class": "Equity", "company_name": "Torrent Pharmaceuticals Limited", "isin": "INE685A01028", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 250000, "market_value_lakhs": 8255.0, "pct_to_nav": 7.81},
            {"asset_class": "Equity", "company_name": "Cipla Limited", "isin": "INE059A01026", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 410000, "market_value_lakhs": 6331.0, "pct_to_nav": 5.99},
            {"asset_class": "Equity", "company_name": "Apollo Hospitals Enterprise Limited", "isin": "INE437A01024", "industry_sector_rating": "Healthcare Services", "quantity": 80000, "market_value_lakhs": 5327.0, "pct_to_nav": 5.04},
            {"asset_class": "Equity", "company_name": "Laurus Labs Limited", "isin": "INE947Q01028", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 1100000, "market_value_lakhs": 5221.0, "pct_to_nav": 4.94},
            {"asset_class": "Equity", "company_name": "Max Healthcare Institute Limited", "isin": "INE027H01010", "industry_sector_rating": "Healthcare Services", "quantity": 520000, "market_value_lakhs": 4481.0, "pct_to_nav": 4.24},
            {"asset_class": "Equity", "company_name": "Aurobindo Pharma Limited", "isin": "INE406A01037", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 310000, "market_value_lakhs": 4312.0, "pct_to_nav": 4.08},
            {"asset_class": "Equity", "company_name": "Divi's Laboratories Limited", "isin": "INE361B01024", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 90000, "market_value_lakhs": 4080.0, "pct_to_nav": 3.86},
            {"asset_class": "Equity", "company_name": "Sai Life Sciences Limited", "isin": "INE982W01015", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 400000, "market_value_lakhs": 3361.0, "pct_to_nav": 3.18},
            {"asset_class": "Equity", "company_name": "Dr. Reddy's Laboratories Limited", "isin": "INE089A01023", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 50000, "market_value_lakhs": 3300.0, "pct_to_nav": 3.12},
            {"asset_class": "Equity", "company_name": "Mankind Pharma Limited", "isin": "INE634S01028", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 130000, "market_value_lakhs": 3100.0, "pct_to_nav": 2.93},
            {"asset_class": "Equity", "company_name": "Fortis Healthcare Limited", "isin": "INE061F01013", "industry_sector_rating": "Healthcare Services", "quantity": 600000, "market_value_lakhs": 3050.0, "pct_to_nav": 2.89},
            {"asset_class": "Equity", "company_name": "JB Chemicals & Pharmaceuticals Limited", "isin": "INE572A01028", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 160000, "market_value_lakhs": 2900.0, "pct_to_nav": 2.74},
            {"asset_class": "Cash & Cash Equivalents", "company_name": "TREPS / Net Current Assets", "isin": "UNKNOWN", "industry_sector_rating": "Sovereign / Cash", "quantity": 1, "market_value_lakhs": 43500.0, "pct_to_nav": 41.15}
        ]
    },
    {
        "amc_name": "WhiteOak Capital Mutual Fund",
        "amc_code": "WOCMF",
        "scheme_name": "WhiteOak Capital Pharma and Healthcare Fund",
        "scheme_code_isin": "INF0W0K01014",
        "portfolio_date": "31-08-2026",
        "holdings": [
            {"asset_class": "Equity", "company_name": "Sun Pharmaceutical Industries Limited", "isin": "INE044A01036", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 560000, "market_value_lakhs": 9800.0, "pct_to_nav": 9.15}, # Increased
            {"asset_class": "Equity", "company_name": "Torrent Pharmaceuticals Limited", "isin": "INE685A01028", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 250000, "market_value_lakhs": 8300.0, "pct_to_nav": 7.75}, # Unchanged
            {"asset_class": "Equity", "company_name": "Cipla Limited", "isin": "INE059A01026", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 440000, "market_value_lakhs": 6820.0, "pct_to_nav": 6.37}, # Increased
            {"asset_class": "Equity", "company_name": "Max Healthcare Institute Limited", "isin": "INE027H01010", "industry_sector_rating": "Healthcare Services", "quantity": 620000, "market_value_lakhs": 5580.0, "pct_to_nav": 5.21}, # Increased
            {"asset_class": "Equity", "company_name": "Apollo Hospitals Enterprise Limited", "isin": "INE437A01024", "industry_sector_rating": "Healthcare Services", "quantity": 75000, "market_value_lakhs": 5100.0, "pct_to_nav": 4.76}, # Decreased
            {"asset_class": "Equity", "company_name": "Laurus Labs Limited", "isin": "INE947Q01028", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 1000000, "market_value_lakhs": 4800.0, "pct_to_nav": 4.48}, # Decreased
            {"asset_class": "Equity", "company_name": "Aurobindo Pharma Limited", "isin": "INE406A01037", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 310000, "market_value_lakhs": 4350.0, "pct_to_nav": 4.06}, # Unchanged
            {"asset_class": "Equity", "company_name": "Divi's Laboratories Limited", "isin": "INE361B01024", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 90000, "market_value_lakhs": 4140.0, "pct_to_nav": 3.87}, # Unchanged
            {"asset_class": "Equity", "company_name": "Biocon Limited", "isin": "INE376G01013", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 1000000, "market_value_lakhs": 3600.0, "pct_to_nav": 3.36}, # NEW ENTRY
            {"asset_class": "Equity", "company_name": "Dr. Reddy's Laboratories Limited", "isin": "INE089A01023", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 55000, "market_value_lakhs": 3630.0, "pct_to_nav": 3.39}, # Increased
            {"asset_class": "Equity", "company_name": "Mankind Pharma Limited", "isin": "INE634S01028", "industry_sector_rating": "Pharmaceuticals & Biotechnology", "quantity": 130000, "market_value_lakhs": 3120.0, "pct_to_nav": 2.91}, # Unchanged
            {"asset_class": "Equity", "company_name": "Fortis Healthcare Limited", "isin": "INE061F01013", "industry_sector_rating": "Healthcare Services", "quantity": 620000, "market_value_lakhs": 3224.0, "pct_to_nav": 3.01}, # Increased
            # Sai Life Sciences and JB Chemicals Exited
            {"asset_class": "Cash & Cash Equivalents", "company_name": "TREPS / Net Current Assets", "isin": "UNKNOWN", "industry_sector_rating": "Sovereign / Cash", "quantity": 1, "market_value_lakhs": 44616.0, "pct_to_nav": 41.68}
        ]
    },

    # ---------------------------------------------------------
    # 6. SBI LARGE & MIDCAP FUND - 31-08-2026
    # ---------------------------------------------------------
    {
        "amc_name": "SBI Mutual Fund",
        "amc_code": "SBIMF",
        "scheme_name": "SBI Large & Midcap Fund",
        "scheme_code_isin": "INF200K01235",
        "portfolio_date": "31-08-2026",
        "holdings": [
            {"asset_class": "Equity", "company_name": "HDFC Bank Limited", "isin": "INE040A01034", "industry_sector_rating": "Financial Services", "quantity": 12000000, "market_value_lakhs": 198000.0, "pct_to_nav": 6.80},
            {"asset_class": "Equity", "company_name": "ICICI Bank Limited", "isin": "INE090A01021", "industry_sector_rating": "Financial Services", "quantity": 14000000, "market_value_lakhs": 170800.0, "pct_to_nav": 5.86},
            {"asset_class": "Equity", "company_name": "Infosys Limited", "isin": "INE009A01021", "industry_sector_rating": "Information Technology", "quantity": 9000000, "market_value_lakhs": 153000.0, "pct_to_nav": 5.25},
            {"asset_class": "Equity", "company_name": "State Bank of India", "isin": "INE062A01020", "industry_sector_rating": "Financial Services", "quantity": 16000000, "market_value_lakhs": 139200.0, "pct_to_nav": 4.78},
            {"asset_class": "Equity", "company_name": "Reliance Industries Limited", "isin": "INE002A01018", "industry_sector_rating": "Oil Gas & Consumable Fuels", "quantity": 4500000, "market_value_lakhs": 137250.0, "pct_to_nav": 4.71},
            {"asset_class": "Equity", "company_name": "Persistent Systems Limited", "isin": "INE262H01013", "industry_sector_rating": "Information Technology", "quantity": 2500000, "market_value_lakhs": 125000.0, "pct_to_nav": 4.29},
            {"asset_class": "Equity", "company_name": "Federal Bank Limited", "isin": "INE171A01029", "industry_sector_rating": "Financial Services", "quantity": 55000000, "market_value_lakhs": 110000.0, "pct_to_nav": 3.78},
            {"asset_class": "Equity", "company_name": "Trent Limited", "isin": "INE849A01020", "industry_sector_rating": "Consumer Services", "quantity": 1500000, "market_value_lakhs": 105000.0, "pct_to_nav": 3.60},
            {"asset_class": "Equity", "company_name": "Larsen & Toubro Limited", "isin": "INE018A01030", "industry_sector_rating": "Construction", "quantity": 2800000, "market_value_lakhs": 103600.0, "pct_to_nav": 3.56},
            {"asset_class": "Equity", "company_name": "Max Healthcare Institute Limited", "isin": "INE027H01010", "industry_sector_rating": "Healthcare Services", "quantity": 1100000, "market_value_lakhs": 99000.0, "pct_to_nav": 3.40},
            {"asset_class": "Equity", "company_name": "Bharat Electronics Limited", "isin": "INE263A01024", "industry_sector_rating": "Capital Goods", "quantity": 32000000, "market_value_lakhs": 96000.0, "pct_to_nav": 3.30},
            {"asset_class": "Cash & Cash Equivalents", "company_name": "TREPS / Net Receivables", "isin": "UNKNOWN", "industry_sector_rating": "Sovereign / Cash", "quantity": 1, "market_value_lakhs": 1300000.0, "pct_to_nav": 44.67}
        ]
    }
]

def seed_database():
    """Populates the database with benchmark realistic multi-AMC datasets."""
    count = 0
    for sample in SAMPLE_DATASETS:
        source_name = f"{sample['amc_name']}_{sample['portfolio_date']}.pdf"
        save_extracted_portfolio(sample, source_file=source_name)
        count += len(sample["holdings"])
    return count
