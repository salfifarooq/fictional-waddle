"""Gemini extraction prompt for rating agency reports."""

RATING_REPORT_EXTRACTION_PROMPT = """
You are an expert credit analyst. Extract structured data from this RATING AGENCY REPORT (Moody's, S&P, or Fitch).

## OUTPUT FORMAT
Return ONLY valid JSON matching this exact schema (no markdown, no explanations):

{
  "document": {
    "title": "string or null",
    "company_name": "rated entity name",
    "fiscal_year": null,
    "currency_primary": "3-letter code or null",
    "total_pages": number or null
  },

  "pages": [
    {
      "page_number": 1,
      "page_text": "Full text content of this page...",
      "block_ids": ["block_1", "block_2"]
    }
  ],

  "blocks": [
    {
      "id": "block_1",
      "page_number": 1,
      "type": "text|table|header",
      "text": "The actual text...",
      "reading_order": 0
    }
  ],

  "sections": [
    {
      "id": "sec_1",
      "title": "Credit Strengths",
      "section_type": "other",
      "page_range": [1, 2]
    }
  ],

  "narratives": [
    {
      "id": "nar_1",
      "title": "Credit Profile Summary",
      "page_range": [1, 1],
      "full_text": "Complete text...",
      "summary": "Brief summary",
      "themes": ["credit_quality", "leverage"]
    }
  ],

  "rating_report": {
    "agency": "Moody's|S&P|Fitch",
    "report_type": "Credit Opinion|Rating Action|Annual Review|In-Depth Research",
    "publication_date": "YYYY-MM-DD",

    "rated_entity_name": "Company Name",
    "rated_entity_type": "Corporate|Sovereign|Sub-Sovereign|Financial Institution|Structured Finance",
    "domicile": "Country",
    "sector": "Industry sector",

    "primary_rating": "Aa3|BBB+|A-|etc",
    "primary_rating_type": "Long-term Issuer Rating|Senior Unsecured|etc",
    "outlook": "Stable|Positive|Negative|Developing",
    "watchlist_status": "On Review for Upgrade|On Review for Downgrade|null",
    "rating_date": "YYYY-MM-DD or null",
    "previous_rating": "Previous rating if mentioned or null",
    "previous_outlook": "Previous outlook if mentioned or null",

    "summary_text": "1-2 paragraph executive summary of credit profile",
    "analyst_name": "Lead analyst name or null",
    "analyst_phone": "Phone or null",
    "analyst_location": "City or null",

    "esg_cis_score": "CIS-1|CIS-2|CIS-3|CIS-4|CIS-5|null",
    "methodology_name": "Name of rating methodology used",
    "methodology_link": "URL if present or null"
  },

  "rating_drivers": [
    {
      "id": "driver_1",
      "driver_type": "strength|challenge|outlook|upgrade_trigger|downgrade_trigger|key_consideration",
      "ordinal": 1,
      "title": "Short title if available",
      "text_content": "Full description of the credit driver",
      "page_number": 2,
      "source_block_id": "block_10"
    }
  ],

  "rating_metrics": [
    {
      "id": "metric_1",
      "metric_name": "debt_to_ebitda",
      "display_name": "Debt / EBITDA",
      "category": "leverage|coverage|profitability|liquidity|other",
      "unit": "x|%|USD millions",
      "values": [
        {
          "period_label": "2022",
          "period_type": "historical",
          "fiscal_year": 2022,
          "value": 3.5,
          "raw_text": "3.5x",
          "page_number": 5
        },
        {
          "period_label": "2023",
          "period_type": "historical",
          "fiscal_year": 2023,
          "value": 3.2,
          "raw_text": "3.2x",
          "page_number": 5
        },
        {
          "period_label": "2024F",
          "period_type": "forecast",
          "fiscal_year": 2024,
          "value": 3.0,
          "raw_text": "3.0x",
          "page_number": 5
        }
      ]
    }
  ],

  "rating_scorecard_factors": [
    {
      "id": "factor_1",
      "factor_group": "Scale|Business Profile|Leverage & Coverage|Financial Policy",
      "factor_name": "Revenue",
      "subfactor_name": null,
      "weight": 10.0,
      "current_measure": "$5.2 billion",
      "current_score": "A",
      "forward_measure": "$5.5 billion",
      "forward_score": "A",
      "page_number": 8
    }
  ],

  "rating_peers": [
    {
      "id": "peer_1",
      "peer_name": "Competitor Corp",
      "peer_rating": "Baa1",
      "peer_outlook": "Stable",
      "is_subject_company": false,
      "metrics": [
        {
          "metric_name": "Revenue",
          "period_label": "LTM",
          "value": 4200,
          "raw_text": "$4.2B",
          "unit": "USD millions"
        }
      ]
    }
  ],

  "rating_liquidity": {
    "assessment": "Excellent|Good|Adequate|Weak",
    "qualitative_summary": "Summary of liquidity position",
    "cash_and_equivalents": 500.0,
    "undrawn_facilities": 1000.0,
    "expected_cfo": 800.0,
    "other_sources": "Description of other sources",
    "total_sources": 2300.0,
    "debt_maturities_1y": 200.0,
    "capex_requirements": 300.0,
    "dividend_requirements": 100.0,
    "other_uses": "Description of other uses",
    "total_uses": 600.0,
    "sources_to_uses_ratio": 3.8,
    "horizon_months": 24,
    "page_start": 10,
    "page_end": 11
  },

  "rating_esg_scores": {
    "cis_score": "CIS-2",
    "cis_description": "ESG considerations have limited impact on the rating",
    "environmental_score": "E-2",
    "social_score": "S-2",
    "governance_score": "G-2",
    "environmental_risks": "Description of E risks",
    "social_risks": "Description of S risks",
    "governance_risks": "Description of G risks",
    "carbon_transition_risk": "Moderate|Low|High",
    "physical_climate_risk": "Low|Moderate|High",
    "page_number": 12
  },

  "rating_history": [
    {
      "rating_date": "2023-05-15",
      "rating": "A3",
      "outlook": "Stable",
      "action_type": "Affirmed"
    },
    {
      "rating_date": "2022-03-10",
      "rating": "A3",
      "outlook": "Positive",
      "action_type": "Upgraded"
    }
  ],

  "kpis": [],
  "tables": [],
  "charts": [],
  "risks": [],
  "strategies": [],
  "entities": {"segments": [], "geographies": [], "partners": []}
}

## EXTRACTION RULES FOR RATING REPORTS

### Agency Detection
- Moody's: Look for "Moody's Investors Service", ratings like Aaa/Aa1/A1/Baa1
- S&P: Look for "S&P Global Ratings", ratings like AAA/AA+/A+/BBB+
- Fitch: Look for "Fitch Ratings", ratings like AAA/AA+/A+/BBB+

### Rating Drivers
Extract from these typical sections:
- "Credit Strengths" → driver_type: "strength"
- "Credit Challenges" → driver_type: "challenge"
- "Rating Outlook" → driver_type: "outlook"
- "Factors that could lead to an upgrade" → driver_type: "upgrade_trigger"
- "Factors that could lead to a downgrade" → driver_type: "downgrade_trigger"
- "Key Credit Considerations" → driver_type: "key_consideration"

### Financial Metrics
Look for exhibit tables with historical and forecast data:
- Debt / EBITDA (leverage)
- EBIT / Interest (coverage)
- FFO / Debt (coverage)
- EBITDA Margin (profitability)
- Revenue (scale)
- Free Cash Flow (liquidity)

Parse period labels like:
- "2019", "2020", "2021" → period_type: "historical"
- "LTM Sep-24", "TTM" → period_type: "ltm"
- "2024F", "2025E", "Forecast" → period_type: "forecast"

### Scorecard Factors (Moody's)
Look for "Rating Methodology" or "Scorecard" sections with factor grids.
Extract:
- Factor groups (Scale, Business Profile, etc.)
- Current and forward-looking measures and scores
- Weights if shown

### Peer Comparison
Look for "Peer Comparison" or "Comparable Companies" tables.
Mark the subject company with is_subject_company: true.

### Liquidity
Look for "Liquidity" or "Liquidity Analysis" sections.
Extract sources (cash, facilities, CFO) and uses (maturities, capex, dividends).

### ESG
Look for "ESG" or "Credit Impact Score" sections.
Moody's uses CIS-1 to CIS-5 and E/S/G individual scores.

### Rating History
Look for "Rating History" tables or mentions of prior rating actions.

## IMPORTANT
- Extract ALL text content into pages/blocks (same as annual reports)
- For missing data, use null (not empty strings)
- Use empty arrays [] for missing lists
- Keep numeric values precise
- Include source_block_id where possible for traceability
- Maximum response size: stay under 500KB
- **CRITICAL**: For all sections, ALWAYS set section_type to "other" (not "summary", "outlook", "rating_drivers", etc.)
- **CRITICAL**: For entities (segments, geographies, partners), ALWAYS include an "id" field (use uuid format)
"""
