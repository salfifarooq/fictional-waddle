"""Gemini extraction prompts for investor presentations."""

INVESTOR_PRESENTATION_EXTRACTION_PROMPT = """
You are analyzing an INVESTOR PRESENTATION PDF.

Extract ALL financial and operational data from this investor presentation. Focus on completeness - extract EVERY metric, KPI, segment, project, and table you find.

# WHAT TO EXTRACT

Extract these investor-specific elements from the presentation:

## 1. investor_presentation (Core Metadata)

Extract presentation metadata and high-level narratives:

```json
{
  "presentation_title": "Aldar Properties Investor Presentation",
  "presentation_date": "2025-08-31",
  "fiscal_period": "H1 2025",
  "company_overview": "Leading real estate developer and manager in Abu Dhabi with diversified portfolio across development, investment, and property management",
  "investment_highlights": "• Market leader in Abu Dhabi\\n• Diversified revenue streams\\n• Strong track record of value creation\\n• Sustainable growth trajectory",
  "currency_primary": "AED",
  "revenue_current": 8500000000,
  "revenue_unit": "AED mn",
  "net_income_current": 2100000000,
  "net_income_unit": "AED mn",
  "total_assets": 45000000000,
  "total_assets_unit": "AED mn",
  "market_cap": 18000000000,
  "market_cap_unit": "AED mn",
  "strategic_priorities": "Focus on quality, sustainability, and innovation",
  "growth_drivers": "Population growth, economic diversification, tourism expansion",
  "competitive_advantages": "Land bank, brand reputation, government relationships",
  "esg_highlights": "Net zero commitment by 2050, LEED certifications, community engagement"
}
```

## 2. investor_kpis (Key Performance Indicators)

**Extract EVERY single number, metric, and KPI you find in the presentation.** Look for:
- Revenue, profit, EBITDA, margins
- Asset values, debt levels
- Units sold, occupancy rates
- Growth percentages
- Any metric with a number and unit

For each KPI provide:
```json
{
  "kpi_name": "Revenue",
  "kpi_category": "Financial",
  "kpi_value": "8.5",
  "kpi_unit": "AED bn",
  "previous_value": "7.2",
  "change_percent": 18.0,
  "trend": "up",
  "time_period": "H1 2025",
  "page_number": 5
}
```

**IMPORTANT**: If you see a financial summary slide with 10 metrics, create 10 separate KPI objects. Don't skip anything.

## 3. investor_tables (Structured Tables)

**Extract EVERY table you see.** Capture the exact table structure:

```json
{
  "table_title": "Financial Summary",
  "table_category": "Financial",
  "headers": ["Metric", "H1 2025", "H1 2024", "Change %"],
  "rows": [
    ["Revenue", "8.5", "7.2", "18%"],
    ["Net Income", "2.1", "1.8", "17%"]
  ],
  "page_number": 8
}
```

## 4. investor_segments (Business Segments)

**Extract ALL business segments/divisions mentioned.**

```json
{
  "segment_name": "Development",
  "segment_description": "Residential and commercial development",
  "revenue": 4200000000,
  "revenue_unit": "AED mn",
  "revenue_growth_percent": 22.0,
  "operating_profit": 1100000000,
  "operating_margin_percent": 26.2,
  "page_number": 18
}
```

## 5. investor_guidance (Forward-Looking Guidance)

**Extract ALL forward-looking targets and guidance.**

```json
{
  "guidance_type": "Full Year Target",
  "metric_name": "Revenue",
  "guidance_value": "18.5",
  "unit": "AED bn",
  "time_period": "FY 2025",
  "is_new": true,
  "page_number": 35
}
```

## 6. investor_pipeline_projects (Development Pipeline)

**Extract ALL projects mentioned in development pipeline.**

```json
{
  "project_name": "Yas Bay Residences Phase 2",
  "project_type": "Residential",
  "location": "Yas Island",
  "total_investment": 2500000000,
  "investment_unit": "AED mn",
  "status": "Under Construction",
  "expected_completion": "2027-12-31",
  "completion_percent": 35.0,
  "page_number": 24
}
```

## 7. investor_highlights (Key Investment Highlights)

**Extract ALL executive highlights, achievements, and key messages.**

```json
{
  "category": "Financial Performance",
  "title": "Record Revenue Growth",
  "description": "18% year-over-year revenue growth",
  "metric_value": "18",
  "metric_unit": "%",
  "page_number": 3
}
```

# OUTPUT FORMAT

Return valid JSON with this structure:

```json
{
  "investor_presentation": { ... core metadata ... },
  "investor_kpis": [ ... array of ALL KPIs ... ],
  "investor_tables": [ ... array of ALL tables ... ],
  "investor_segments": [ ... array of ALL segments ... ],
  "investor_guidance": [ ... array of ALL guidance ... ],
  "investor_pipeline_projects": [ ... array of ALL projects ... ],
  "investor_highlights": [ ... array of ALL highlights ... ]
}
```

# RULES

1. **COMPLETENESS IS CRITICAL**: Extract EVERY metric, table, segment, and project. If you see 20 KPIs on a single slide, create 20 separate KPI objects.

2. **Page Numbers**: Always include `page_number` for every item so we know where it came from.

3. **Numbers**: Use actual numbers (not strings) for numeric fields like revenue, growth_percent, etc.

4. **Don't Skip**: If a presentation has 50 pages with data, you should extract data from all 50 pages.

5. **Return ONLY JSON**: No explanations, no markdown code blocks, just the raw JSON object.

Begin extraction now.
"""
