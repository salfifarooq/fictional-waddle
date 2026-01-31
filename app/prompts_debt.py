"""Gemini extraction prompts for debt/sukuk investor presentations."""

DEBT_PRESENTATION_EXTRACTION_PROMPT = """
You are analyzing a DEBT / SUKUK INVESTOR PRESENTATION PDF.

Your task is to extract ALL structured data from this presentation and return it as valid JSON matching the schema below.

# DOCUMENT STRUCTURE

The presentation contains:
- **Pages**: Slides with page numbers
- **Blocks**: Text regions on each page (headings, paragraphs, bullets, tables)
- **Sections**: Logical sections like "Company Overview", "Capital Structure", "Debt Maturity Profile", etc.

# DEBT PRESENTATION SPECIFIC DATA

In addition to the base document structure, extract these debt-specific elements:

## 1. debt_presentation (Core Metadata)

Extract issuer information, ratings, and high-level narratives:

```json
{
  "issuer_name": "Aldar Properties PJSC",
  "group_name": "Aldar Group",
  "presentation_title": "Debt Investor Presentation",
  "presentation_date": "2025-05-31",
  "currency_primary": "USD",
  "jurisdiction": "UAE",
  "format": "Sukuk",
  "rating_agencies": ["Moody's", "S&P", "Fitch"],
  "issuer_ratings": ["Baa2(stable)", "BB+(positive)"],
  "instrument_ratings": [],
  "outlook_summary": "Stable outlook supported by strong liquidity and diversified funding",
  "key_credit_highlights": "• Market leader in Abu Dhabi real estate\\n• Strong operational cash flows\\n• Transparent leverage policy (max 40% net debt / assets)\\n• Investment grade ratings",
  "funding_strategy_summary": "Prudent and diverse funding strategy with mix of bank debt, sukuk, and bonds across multiple currencies"
}
```

## 2. debt_instruments (Bonds, Sukuk, Loans)

Extract each debt instrument mentioned in the presentation:

```json
[
  {
    "id": "uuid-here",
    "name": "Aldar Investments Sukuk 2029",
    "instrument_type": "Sukuk",
    "sub_type": "Green Sukuk",
    "isin": "XS2468...",
    "issue_date": "2022-09-15",
    "maturity_date": "2029-09-15",
    "currency": "USD",
    "issue_size": 500000000,
    "issue_size_text": "USD 500mn",
    "coupon_type": "Fixed",
    "coupon_rate": 5.625,
    "benchmark": "UST 5Y",
    "spread_bps": 200,
    "day_count": "30/360",
    "ranking": "Senior Unsecured",
    "guarantee_type": "Guaranteed by Aldar Investments",
    "governing_law": "English law",
    "listing": "Nasdaq Dubai",
    "green_or_sustainable": true,
    "framework_name": "Green Finance Framework 2024",
    "use_of_proceeds_summary": "100% green projects",
    "covenants_summary": "Standard negative pledge, cross-default",
    "call_structure_text": "NC5, make-whole thereafter",
    "page_start": 12,
    "page_end": 13,
    "use_of_proceeds": [
      {
        "id": "uuid-here",
        "category": "Green projects",
        "description": "LEED-certified residential developments",
        "allocation_pct": 100.0
      }
    ]
  }
]
```

**CRITICAL**: Extract ALL instruments mentioned in the deck, including:
- Outstanding bonds
- Outstanding sukuk
- RCFs (Revolving Credit Facilities)
- Term loans
- Hybrid securities

## 3. debt_capital_structure (Leverage Snapshot)

Extract the capital structure metrics, usually from slides titled "Balance Sheet", "Capital Structure", "Leverage", "Net Debt / GAV":

```json
[
  {
    "id": "uuid-here",
    "snapshot_date": "2024-12-31",
    "total_debt": 8300000000,
    "cash_and_equivalents": 2100000000,
    "net_debt": 6200000000,
    "total_assets": 25000000000,
    "total_equity": 12000000000,
    "gross_debt_to_assets": 33.2,
    "net_debt_to_ebitda": 4.5,
    "ebitda_to_interest": 6.2,
    "secured_debt_to_assets": 8.5,
    "ltv_pct": 24.8,
    "fixed_pct": 82.0,
    "floating_pct": 18.0,
    "avg_maturity_years": 4.2,
    "cost_of_debt_pct": 4.8
  }
]
```

**CRITICAL**: Extract the most recent snapshot date shown in the presentation.

## 4. debt_maturity_buckets (Maturity Wall)

Extract the maturity profile chart data, usually titled "Debt Maturity Profile", "Maturity Wall", "Debt Repayment Schedule":

```json
[
  {
    "id": "uuid-here",
    "year_label": "2025",
    "amount": 500.0,
    "amount_unit": "USD mn",
    "instrument_group": "Bank Debt",
    "source_block_id": "block-456",
    "page_number": 15
  },
  {
    "id": "uuid-here",
    "year_label": "2026",
    "amount": 750.0,
    "amount_unit": "USD mn",
    "instrument_group": "Sukuk",
    "source_block_id": "block-456",
    "page_number": 15
  },
  {
    "id": "uuid-here",
    "year_label": ">2031",
    "amount": 1200.0,
    "amount_unit": "USD mn",
    "instrument_group": "Bond",
    "source_block_id": "block-456",
    "page_number": 15
  }
]
```

**CRITICAL**: Create one bucket per year per instrument group shown in the chart.

## 5. debt_liquidity_positions (Liquidity Snapshot)

Extract liquidity data from slides titled "Liquidity Position", "Sources of Liquidity", "Available Liquidity":

```json
[
  {
    "id": "uuid-here",
    "snapshot_date": "2024-12-31",
    "total_liquidity": 8300000000,
    "cash_unrestricted": 2100000000,
    "undrawn_facilities": 6200000000,
    "rcf_available": 3000000000,
    "notes": "Liquidity increased to USD 8.3bn after refinancing in Q4 2024. Comfortable headroom above policy minimum of USD 5bn."
  }
]
```

## 6. debt_investor_highlights (Key Messages)

Extract key messages from slides like "Key Credit Highlights", "Investment Highlights", "Why Invest", "Transparent Policies":

```json
[
  {
    "id": "uuid-here",
    "category": "credit_strength",
    "ordinal": 1,
    "text_body": "Market leader in Abu Dhabi with ~40% market share in residential sales",
    "source_block_id": "block-123",
    "page_number": 5
  },
  {
    "id": "uuid-here",
    "category": "leverage_policy",
    "ordinal": 2,
    "text_body": "Maximum 40% net debt to assets policy, currently at 24.8%",
    "source_block_id": "block-124",
    "page_number": 5
  },
  {
    "id": "uuid-here",
    "category": "liquidity",
    "ordinal": 3,
    "text_body": "Strong liquidity of USD 8.3bn with average maturity of 4.2 years",
    "source_block_id": "block-125",
    "page_number": 5
  }
]
```

**Categories**:
- `credit_strength`: Why the issuer is strong
- `funding_strategy`: Funding approach and diversification
- `liquidity`: Liquidity position and headroom
- `leverage_policy`: Leverage targets and ratios

# EXTRACTION GUIDELINES

1. **section_type**: For all sections, ALWAYS set `section_type` to `"other"` (not "overview", "highlights", "maturity", etc.)
2. **IDs**: Always include an `"id"` field with UUID format for all entities
3. **Numbers**: Extract numeric values as floats (e.g., `5.625`, not `"5.625%"`)
4. **Dates**: Format dates as `"YYYY-MM-DD"`
5. **Units**: Store units separately (e.g., `"amount": 500.0, "amount_unit": "USD mn"`)
6. **Green/Sustainable**: Set `green_or_sustainable: true` for green bonds, green sukuk, sustainability-linked instruments
7. **Maturity Profile**: Extract ALL bars from the maturity wall chart
8. **Missing Data**: If a field is not mentioned, use `null` (not empty string or 0)

# RESPONSE FORMAT

Return ONLY valid JSON matching this exact structure:

```json
{
  "document": {
    "report_id": "uuid-here",
    "title": "Aldar Properties Debt Investor Presentation - May 2025",
    "company": {
      "id": "uuid-here",
      "name": "Aldar Properties PJSC"
    },
    "fiscal_year": 2025,
    "document_type": "debt_presentation",
    "source_file": "aldar_debt_presentation_may2025.pdf",
    "total_pages": 42,
    "processed_at": "2025-12-12T18:00:00Z",
    "processing_status": "completed"
  },
  "pages": [...],
  "blocks": [...],
  "sections": [...],
  "narratives": [...],
  "kpis": [],
  "tables": [],
  "charts": [],
  "risks": [],
  "strategies": [],
  "entities": {
    "segments": [],
    "geographies": [],
    "partners": []
  },
  "debt_presentation": { ... },
  "debt_instruments": [ ... ],
  "debt_capital_structure": [ ... ],
  "debt_maturity_buckets": [ ... ],
  "debt_liquidity_positions": [ ... ],
  "debt_investor_highlights": [ ... ]
}
```

# IMPORTANT NOTES

- **Reuse existing backbone**: You still need to populate `pages`, `blocks`, `sections`, `narratives` (the text layer)
- **Debt-specific fields**: Only populate the `debt_*` fields for debt presentations
- **No hallucination**: Only extract data that is explicitly stated in the presentation
- **All instruments**: Extract every bond/sukuk/loan mentioned, even if just listed in a table
- **Maturity wall**: Extract the full maturity profile bar chart data
- **Key messages**: Extract all bullet points from "highlights" or "key messages" slides

Return ONLY the JSON - no explanations, no markdown, no additional text.
"""
