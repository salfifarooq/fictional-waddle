# Debt Presentations Processing

Extract structured data from debt investor presentations, bond prospectuses, and sukuk documentation.

## Overview

The debt presentation feature processes fixed income investor materials to extract:
- **Issuer Information**: Company details, ratings, and jurisdiction
- **Debt Instruments**: Bonds, sukuk, loans with full specifications
- **Capital Structure**: Breakdown of debt by type, maturity, and seniority
- **Maturity Profile**: Debt maturities by time bucket
- **Liquidity Position**: Sources and uses of cash, coverage ratios
- **Use of Proceeds**: How debt proceeds will be utilized
- **Credit Highlights**: Key strengths and credit considerations

## Data Structure

### Debt Presentation (debt_presentations)
- Issuer name and group
- Presentation title and date
- Currency and jurisdiction
- Format (Rule 144A, Reg S, public offering, etc.)
- Rating agencies and ratings (issuer, instrument, outlook)
- Key credit highlights
- Funding strategy summary

### Debt Instruments (debt_instruments)
- Instrument name and type (bond, sukuk, loan, facility)
- Sub-type (senior unsecured, secured, subordinated, etc.)
- ISIN and other identifiers
- Issue and maturity dates
- Principal amount, currency, and denomination
- Coupon/profit rate and payment frequency
- Call/put provisions
- Covenants and security
- Ratings and pricing

### Use of Proceeds (debt_use_of_proceeds)
- Category (refinancing, capex, M&A, general corporate)
- Amount and percentage of total
- Description and purpose
- Priority level

### Capital Structure (debt_capital_structure)
- Debt type and seniority
- Principal outstanding
- Maturity date and weighted average life
- Interest rate (weighted average)
- Percentage of total debt
- Security/collateral

### Maturity Buckets (debt_maturity_buckets)
- Time period (e.g., "0-1 year", "1-3 years", "3-5 years", "5-10 years")
- Amount maturing in period
- Percentage of total debt
- Number of instruments
- Key instruments maturing

### Liquidity Position (debt_liquidity_positions)
- As-of date
- Cash and equivalents
- Undrawn facilities
- Expected cash flow from operations
- Other sources
- Total sources
- Debt maturities within period
- Capex requirements
- Dividend/distribution requirements
- Other uses
- Total uses
- Sources/uses coverage ratio

### Investor Highlights (debt_investor_highlights)
- Category (credit_strength, ESG, governance, etc.)
- Highlight type (strength, consideration, milestone)
- Title and description
- Supporting metrics
- Significance

## API Endpoints

### Upload Debt Presentation
```bash
POST /reports
Content-Type: multipart/form-data

# Form data
file: bond_offering_2024.pdf
document_type: debt_presentation
```

### Get Presentation Metadata
```bash
GET /reports/{report_id}

# Filter for debt presentations in the response
# Look for document_type: "debt_presentation"

# Returns basic report info plus embedded debt_presentation data
```

## Data Models

### DebtPresentation
Core issuer information and ratings

### DebtInstrument
Individual bonds, sukuk, loans, facilities

### DebtUseOfProceeds
How debt proceeds will be used

### DebtCapitalStructure
Breakdown of total debt by type and maturity

### DebtMaturityBucket
Debt maturities grouped by time period

### DebtLiquidityPosition
Liquidity sources and uses analysis

### DebtInvestorHighlight
Key credit strengths and considerations

## Example: Full Workflow

```bash
# 1. Upload debt presentation
curl -X POST "http://localhost:8001/reports" \
  -F "file=@sukuk_prospectus_2024.pdf" \
  -F "document_type=debt_presentation"

# Response: {"report_id": "abc-123", "status": "completed"}

# 2. Get full report (includes embedded debt presentation data)
curl "http://localhost:8001/reports/abc-123"

# 3. Access nested data
# The response includes:
# - debt_presentation: issuer info, ratings
# - instruments: list of all debt instruments
# - capital_structure: debt breakdown
# - maturity_buckets: maturity profile
# - liquidity_positions: liquidity analysis
# - use_of_proceeds: proceeds allocation
# - investor_highlights: credit highlights
```

## Extracted Data Examples

### Debt Instrument
```json
{
  "name": "Acme Corp 5.5% Senior Unsecured Notes due 2029",
  "instrument_type": "bond",
  "sub_type": "senior_unsecured",
  "isin": "US123456AB89",
  "issue_date": "2024-11-15",
  "maturity_date": "2029-11-15",
  "principal_amount": 1000000000,
  "currency": "USD",
  "denomination": 200000,
  "coupon_rate": 5.5,
  "payment_frequency": "semi-annual",
  "call_date": "2027-11-15",
  "call_price": 102.75,
  "covenants": "Negative pledge, change of control put",
  "ratings_summary": "BBB+ (S&P), Baa1 (Moody's)",
  "issue_price": 99.5
}
```

### Capital Structure
```json
{
  "debt_type": "Senior Unsecured Bonds",
  "seniority": "senior",
  "principal_outstanding": 3500000000,
  "maturity_date": "Various",
  "weighted_avg_life": 4.2,
  "interest_rate_pct": 5.3,
  "pct_of_total_debt": 58.3,
  "security_collateral": "None - unsecured"
}
```

### Maturity Bucket
```json
{
  "time_period": "1-3 years",
  "amount_maturing": 1200000000,
  "pct_of_total": 20.0,
  "num_instruments": 3,
  "key_instruments": "2026 Sukuk ($500M), 2027 Notes ($700M)"
}
```

### Liquidity Position
```json
{
  "as_of_date": "2024-09-30",
  "cash_and_equivalents": 2500000000,
  "undrawn_facilities": 1500000000,
  "expected_cfo_12m": 3000000000,
  "total_sources": 7000000000,
  "debt_maturities_12m": 800000000,
  "capex_requirements_12m": 1200000000,
  "dividend_requirements": 500000000,
  "total_uses": 2500000000,
  "sources_to_uses_ratio": 2.8
}
```

## Use Cases

### 1. Fixed Income Research
- Analyze bond and sukuk offerings
- Compare debt structures across issuers
- Track maturity profiles and refinancing needs
- Assess liquidity and coverage ratios

### 2. Credit Analysis
- Extract key credit metrics
- Review capital structure and seniority
- Analyze covenant packages
- Assess refinancing risk

### 3. Portfolio Management
- Track debt holdings and maturities
- Monitor rating changes
- Review use of proceeds
- Assess liquidity positions

### 4. Issuance Planning
- Benchmark against peer issuances
- Analyze market terms and pricing
- Review covenant structures
- Plan maturity ladder

## Processing Workflow

```mermaid
graph LR
    A[Upload PDF] --> B[Gemini Extraction]
    B --> C[Parse Debt Terms]
    C --> D[Structure Data]
    D --> E[Store in PostgreSQL]
    E --> F[View via API/Frontend]
```

1. **Upload**: POST debt presentation PDF with `document_type=debt_presentation`
2. **Extraction**: Gemini AI parses complex debt terms and structures
3. **Structuring**: Organize instruments, covenants, terms
4. **Storage**: Store in specialized debt tables
5. **Retrieval**: Access via API endpoints

## Supported Document Types

- **Bond Prospectuses**: New bond offerings (Rule 144A, Reg S, public)
- **Sukuk Documentation**: Islamic finance instruments
- **Loan Documentation**: Term loans, revolving facilities
- **Offering Circulars**: Private placements
- **Investor Presentations**: Debt-focused presentations
- **Update Documents**: Amendments, exchanges, consent solicitations

## Performance Considerations

- **Processing time**: 4-8 minutes for complex debt documents (50-200 pages)
- **Extraction accuracy**: 85-95% for well-formatted prospectuses
- **Storage**: ~2-5MB per document (depends on complexity)
- **Complex instruments**: Structured products may require manual review

## Best Practices

### For Optimal Extraction:
- Use official prospectus or offering circular
- Ensure PDF is text-based (not scanned)
- Include full terms and conditions section
- Provide pricing supplement if available

### For Sukuk:
- System handles both conventional and Islamic terms
- Extracts profit rates as well as coupons
- Recognizes sukuk-specific structures

## Troubleshooting

### Instrument Details Missing
- Verify PDF includes full term sheet
- Check if terms are in images/tables (may not extract well)
- Review pricing supplement separately if needed

### Incorrect Amounts or Dates
- Verify source document has clear formatting
- Check for amendments or updates to original terms
- Ensure currency is clearly specified

### Rating Information Missing
- Some documents may not include ratings
- Check if ratings were assigned post-issuance
- Review rating agency reports separately

## Integration with Other Features

### Combine with Rating Reports
- Upload issuer rating reports separately
- Cross-reference ratings and credit analysis
- Track rating changes over time

### Link to Annual Reports
- Same issuer's annual reports provide context
- Financial metrics for covenant compliance
- Business overview and strategy

## Related Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) - Overall system architecture
- [README.md](README.md) - Getting started guide
- [RATING_AGENCY_IMPLEMENTATION_SUMMARY.md](RATING_AGENCY_IMPLEMENTATION_SUMMARY.md) - Rating reports
- [API Documentation](http://localhost:8001/docs) - Interactive API docs

## Common Debt Types Supported

### Conventional Bonds
- Senior Secured
- Senior Unsecured
- Subordinated
- Convertible
- Perpetual

### Islamic Finance (Sukuk)
- Murabaha
- Ijara
- Wakala
- Musharaka
- Hybrid structures

### Bank Facilities
- Term Loans
- Revolving Credit Facilities
- Bridge Loans
- Letters of Credit

## Covenant Extraction

The system extracts and categorizes:
- **Affirmative Covenants**: Required actions
- **Negative Covenants**: Prohibited actions (negative pledge, liens, etc.)
- **Financial Covenants**: Ratio requirements (leverage, coverage, etc.)
- **Events of Default**: Triggers and consequences
- **Change of Control**: Put rights and step-up provisions

## Future Enhancements

Planned features:
- Covenant compliance tracking
- Maturity ladder visualization
- Waterfall analysis for secured structures
- Automated rating watch integration
- Cross-default detection
