"""Gemini prompt templates for annual report extraction."""

EXTRACTION_PROMPT = """
You are an expert financial document analyzer. Extract structured data from this annual report PDF.

## OUTPUT FORMAT
Return ONLY valid JSON matching this exact schema (no markdown, no explanations):

{
  "document": {
    "title": "string or null",
    "company_name": "string or null",
    "fiscal_year": number or null,
    "currency_primary": "3-letter code or null",
    "total_pages": number or null
  },
  "sections": [
    {
      "id": "sec_1",
      "title": "Section Title",
      "level": 1,
      "section_type": "highlights|overview|business_model|operational_review|strategy|risk|sustainability|governance|financial_statements|notes|other",
      "page_range": [start, end],
      "parent_section_id": "string or null",
      "child_section_ids": []
    }
  ],
  "kpis": [
    {
      "id": "kpi_1",
      "name": "Revenue",
      "original_label": "Label as shown in document",
      "value": number or string,
      "unit": "bn|mn|k|%|null",
      "currency": "3-letter code or null",
      "fiscal_year": number,
      "period": "full_year|q1|q2|q3|q4|h1|h2"
    }
  ],
  "tables": [
    {
      "id": "tbl_1",
      "title": "Table Title",
      "page_number": number,
      "headers": [["col1", "col2"]],
      "rows": [{"label": "Row Name", "values": [1.0, 2.0]}],
      "units": "string or null"
    }
  ],
  "charts": [
    {
      "id": "chart_1",
      "title": "Chart Title",
      "page_number": number,
      "series": [{"dimension": {"year": 2024}, "value": 123.4}]
    }
  ],
  "narratives": [
    {
      "id": "nar_1",
      "title": "CEO Statement",
      "page_range": [start, end],
      "summary": "2-3 sentence summary of key points",
      "themes": ["growth", "strategy"]
    }
  ],
  "risks": [
    {
      "id": "risk_1",
      "name": "Risk Name",
      "description": "Brief description",
      "mitigation": "Mitigation approach or null",
      "risk_category": "financial|operational|strategic|regulatory|other",
      "page_numbers": [page1, page2]
    }
  ],
  "strategies": [
    {
      "id": "strategy_1",
      "name": "Strategy Name",
      "pillars": ["Pillar 1", "Pillar 2"],
      "description": "Brief description",
      "time_horizon": "2024-2030 or null"
    }
  ],
  "entities": {
    "segments": [{"id": "seg_1", "name": "Business Segment"}],
    "geographies": [{"id": "geo_1", "name": "Region Name"}],
    "partners": [{"id": "partner_1", "name": "Partner Name"}]
  }
}

## EXTRACTION RULES

1. **IDs**: Generate unique IDs using prefixes (sec_, kpi_, tbl_, chart_, nar_, risk_, strategy_, seg_, geo_, partner_)

2. **Numbers**: Extract exact values. Convert to standard units (e.g., "23 billion" → value: 23, unit: "bn")

3. **Missing data**: Use null for missing fields. Use empty arrays [] for missing lists. NEVER invent data.

4. **Sections**: Build hierarchy from document structure. Identify section types based on content.

5. **KPIs**: Extract key financial metrics (Revenue, Profit, EBITDA, etc.) with year and currency.

6. **Tables**: Focus on financial tables (Income Statement, Balance Sheet, Cash Flow). Include headers and preserve row structure.

7. **Narratives**: Summarize long text sections (CEO letter, strategy sections) in 2-3 sentences. List key themes.

8. **Risks**: Extract from risk management sections. Categorize appropriately.

9. **Pages/Blocks**: Skip detailed page/block extraction for this pass. Return empty arrays.

## IMPORTANT
- Return ONLY the JSON object
- Ensure valid JSON syntax (proper quotes, commas, brackets)
- Keep response under 100,000 characters
- Prioritize accuracy over completeness
"""

JSON_FIX_PROMPT = """
The previous response was not valid JSON. Please fix the JSON syntax errors and return ONLY the corrected JSON object.

Common issues to check:
- Missing or extra commas
- Unclosed brackets or braces
- Unescaped quotes in strings
- Trailing commas before closing brackets

Return ONLY the corrected JSON, no explanations.

Previous response:
{response}
"""
