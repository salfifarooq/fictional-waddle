# Investor Presentations Processing

Extract structured data from investor presentation decks and roadshow materials.

## Overview

The investor presentation feature processes investor decks, roadshow presentations, and corporate presentations to extract:
- **Core Metadata**: Presentation title, date, and company overview
- **Financial Summary**: Revenue, income, assets, market cap
- **KPIs & Metrics**: Key performance indicators with trends
- **Business Segments**: Segment-level performance and metrics
- **Forward Guidance**: Future projections and targets
- **Pipeline Projects**: Major projects and investments
- **Key Highlights**: Strategic achievements and milestones
- **Tables**: Structured financial and operational tables

## Data Structure

### Investor Presentation (investor_presentations)
- Presentation title and date
- Fiscal period
- Company overview and investment highlights
- High-level financial metrics (revenue, net income, assets, market cap)
- Strategic priorities and growth drivers
- Competitive advantages
- ESG highlights

### KPIs (investor_kpis)
- KPI name and category
- Current value and unit
- Previous value and change percentage
- Trend (improving, declining, stable)
- Description and context
- Time period and comparison period

### Business Segments (investor_segments)
- Segment name and description
- Revenue and operating profit
- Growth rates and margins
- Asset allocation
- Employee count
- Key projects and strategic focus

### Forward Guidance (investor_guidance)
- Metric name and guidance type
- Target value or range (low/high)
- Time period
- Assumptions and confidence level
- Status (new, reaffirmed, revised)

### Pipeline Projects (investor_pipeline_projects)
- Project name and type
- Segment and location
- Total investment and investment to date
- Expected revenue and returns
- Timeline (start date, expected completion)
- Completion percentage
- Strategic importance and milestones

### Key Highlights (investor_highlights)
- Category and highlight type
- Title and description
- Associated metrics and values
- Time period and significance

### Tables (investor_tables)
- Table title and category
- Table type (financial, operational, etc.)
- Headers and rows (stored as JSONB)
- Units and time period
- Notes

## API Endpoints

### Upload Investor Presentation
```bash
POST /reports
Content-Type: multipart/form-data

# Form data
file: investor_deck_2024.pdf
document_type: investor_presentation
```

### Get Presentation Metadata
```bash
GET /reports/{report_id}/investor-presentation

# Returns
{
  "presentation_title": "Acme Corp Investor Presentation",
  "presentation_date": "2024-11-15",
  "fiscal_period": "Q3 2024",
  "company_overview": "Leading provider of...",
  "investment_highlights": "Strong growth trajectory...",
  "revenue_current": 5000000000,
  "revenue_unit": "USD",
  "net_income_current": 750000000,
  "net_income_unit": "USD",
  "market_cap": 25000000000,
  "strategic_priorities": "1. Expand into new markets...",
  "growth_drivers": "Digital transformation...",
  "competitive_advantages": "Market leadership...",
  "esg_highlights": "Carbon neutral by 2030..."
}
```

### Get KPIs
```bash
GET /reports/{report_id}/investor-kpis

# Returns list of KPIs
[
  {
    "kpi_name": "Customer Growth",
    "kpi_category": "customer_metrics",
    "kpi_value": "5M",
    "kpi_unit": "customers",
    "previous_value": "4.2M",
    "change_percent": 19.05,
    "trend": "improving",
    "description": "Total active customers",
    "time_period": "Q3 2024",
    "comparison_period": "Q3 2023"
  },
  ...
]
```

### Get Business Segments
```bash
GET /reports/{report_id}/investor-segments

# Returns segment performance
[
  {
    "segment_name": "Cloud Services",
    "segment_description": "Enterprise cloud infrastructure",
    "revenue": 2500000000,
    "revenue_unit": "USD",
    "revenue_growth_percent": 35.5,
    "operating_profit": 625000000,
    "operating_profit_unit": "USD",
    "operating_margin_percent": 25.0,
    "employees": 5000,
    "key_projects": "Data center expansion in APAC",
    "strategic_focus": "AI and machine learning services"
  },
  ...
]
```

### Get Forward Guidance
```bash
GET /reports/{report_id}/investor-guidance

# Returns guidance and targets
[
  {
    "guidance_type": "revenue",
    "metric_name": "Total Revenue",
    "guidance_value": "6.5B",
    "guidance_range_low": "6.2B",
    "guidance_range_high": "6.8B",
    "unit": "USD",
    "time_period": "FY 2024",
    "assumptions": "Assuming stable macro conditions",
    "confidence_level": "high",
    "is_new": false,
    "is_reaffirmed": true,
    "is_revised": false
  },
  ...
]
```

### Get Pipeline Projects
```bash
GET /reports/{report_id}/investor-pipeline-projects

# Returns major projects and investments
[
  {
    "project_name": "APAC Data Center Expansion",
    "project_type": "infrastructure",
    "segment": "Cloud Services",
    "location": "Singapore",
    "description": "Build 3 new hyperscale data centers",
    "total_investment": 1500000000,
    "investment_unit": "USD",
    "investment_to_date": 450000000,
    "expected_revenue": 500000000,
    "expected_revenue_unit": "USD annual",
    "expected_return_percent": 18.0,
    "status": "in_progress",
    "start_date": "2023-06-01",
    "expected_completion": "2025-12-31",
    "completion_percent": 30.0,
    "strategic_importance": "Critical for APAC market penetration",
    "key_milestones": "DC1 operational Q2 2024, DC2 Q4 2024, DC3 Q2 2025"
  },
  ...
]
```

### Get Key Highlights
```bash
GET /reports/{report_id}/investor-highlights

# Returns strategic highlights
[
  {
    "category": "product_launch",
    "highlight_type": "achievement",
    "title": "AI Platform Launch",
    "description": "Successfully launched new AI platform with 1000+ customers",
    "metric_value": "1000",
    "metric_unit": "customers",
    "time_period": "Q3 2024",
    "significance": "Establishes market leadership in AI space"
  },
  ...
]
```

### Get Tables
```bash
GET /reports/{report_id}/investor-tables

# Returns structured tables
[
  {
    "table_title": "Revenue by Geography",
    "table_category": "financial",
    "table_type": "revenue_breakdown",
    "headers": {
      "columns": ["Region", "FY 2023", "FY 2024E", "Growth %"]
    },
    "rows": [
      {"data": ["North America", "3.2B", "3.8B", "18.8%"]},
      {"data": ["EMEA", "1.5B", "1.9B", "26.7%"]},
      {"data": ["APAC", "0.8B", "1.2B", "50.0%"]}
    ],
    "units": "USD",
    "time_period": "FY 2023-2024"
  },
  ...
]
```

## Use Cases

### 1. Investment Analysis
- Quickly extract key metrics from investor decks
- Compare segment performance across quarters
- Track guidance changes over time
- Analyze pipeline projects and capital allocation

### 2. Competitive Research
- Compare competitor presentations
- Benchmark KPIs and growth rates
- Analyze strategic priorities and positioning

### 3. Due Diligence
- Extract comprehensive company overview
- Analyze financial metrics and trends
- Review pipeline projects and investments
- Assess strategic direction

### 4. Market Research
- Track industry trends through presentations
- Analyze segment growth patterns
- Monitor capital allocation strategies

## Processing Workflow

```mermaid
graph LR
    A[Upload PDF] --> B[Gemini Extraction]
    B --> C[Parse Presentation]
    C --> D[Extract Components]
    D --> E[Store in PostgreSQL]
    E --> F[View via API/Frontend]
```

1. **Upload**: POST investor deck PDF with `document_type=investor_presentation`
2. **Extraction**: Gemini AI analyzes slides and extracts structured data
3. **Parsing**: Separate KPIs, segments, guidance, projects, etc.
4. **Storage**: Data stored in specialized tables
5. **Retrieval**: Access via dedicated endpoints

## Data Models

### InvestorPresentation
Core presentation metadata and financial summary

### InvestorKPI
Key performance indicators with trends

### InvestorSegment
Business segment performance and metrics

### InvestorGuidance
Forward-looking guidance and targets

### InvestorPipelineProject
Major projects and capital investments

### InvestorHighlight
Strategic achievements and milestones

### InvestorTable
Structured financial and operational tables

## Example: Full Workflow

```bash
# 1. Upload investor presentation
curl -X POST "http://localhost:8001/reports" \
  -F "file=@investor_deck_q3_2024.pdf" \
  -F "document_type=investor_presentation"

# Response: {"report_id": "abc-123", "status": "completed"}

# 2. Get presentation overview
curl "http://localhost:8001/reports/abc-123/investor-presentation"

# 3. Get all KPIs
curl "http://localhost:8001/reports/abc-123/investor-kpis"

# 4. Get segment performance
curl "http://localhost:8001/reports/abc-123/investor-segments"

# 5. Get forward guidance
curl "http://localhost:8001/reports/abc-123/investor-guidance"

# 6. Get pipeline projects
curl "http://localhost:8001/reports/abc-123/investor-pipeline-projects"

# 7. Get key highlights
curl "http://localhost:8001/reports/abc-123/investor-highlights"

# 8. Get structured tables
curl "http://localhost:8001/reports/abc-123/investor-tables"
```

## Frontend Integration

The frontend provides a dedicated Investor Presentations view:
- **Overview**: Company info, financial summary, strategic priorities
- **KPIs Dashboard**: Visual charts of key metrics with trends
- **Segments**: Segment-level performance breakdown
- **Pipeline**: Project timeline and investment tracker
- **Guidance**: Target metrics and assumptions
- **Tables**: Interactive financial tables

## Performance Considerations

- **Processing time**: 3-7 minutes for typical 30-50 slide deck
- **Storage**: ~1-3MB per presentation (depending on tables and complexity)
- **Extraction accuracy**: 90%+ for well-structured presentations
- **Table parsing**: Works best with clearly formatted tables

## Best Practices

### For Optimal Extraction:
- Use text-based PDFs (not scanned images)
- Ensure clear table formatting
- Include metric labels and units
- Provide date/period labels on slides

### For Large Presentations:
- Consider splitting very large decks (100+ slides)
- Processing time scales with slide count
- Monitor Gemini API quota usage

## Troubleshooting

### Presentation Not Parsing
- Verify PDF is text-based (not image scan)
- Check file size (max 100MB)
- Ensure it's an investor/corporate presentation
- Review Gemini API logs for errors

### Missing Segments or Projects
- Some presentations may not include these sections
- Check raw extraction in `reports.raw_extraction` field
- AI does best-effort extraction based on content

### Incorrect Metric Values
- Verify source presentation has clear labels
- Check for unusual formatting or notation
- Report issues to improve extraction prompts

## Related Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) - Overall system architecture
- [README.md](README.md) - Getting started guide
- [API Documentation](http://localhost:8001/docs) - Interactive API docs
- [Presentation Generator](PRESENTATION_GENERATOR.md) - Auto-generate presentations
