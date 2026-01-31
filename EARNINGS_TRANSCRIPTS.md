# Earnings Transcripts Processing

Extract and analyze earnings call transcripts with AI-powered insights generation.

## Overview

The earnings transcript feature processes quarterly/annual earnings call transcripts and extracts:
- **Speakers & Participants**: Company executives and analysts
- **Statements**: Individual remarks with sentiment analysis
- **Q&A Pairs**: Questions from analysts and management responses
- **Topics**: Key discussion themes
- **Guidance**: Forward-looking statements and projections
- **Metrics**: Financial metrics mentioned during the call
- **Deals**: M&A, partnerships, and strategic transactions
- **AI Insights**: Auto-generated investment insights and recommendations

## Data Structure

### Core Metadata (earnings_transcripts)
- Company name and event details
- Event date and fiscal period
- Participants list (executives and analysts)
- Call duration
- Summaries of prepared remarks and Q&A

### Speakers (transcript_speakers)
- Speaker name, role, and title
- Affiliation (company or firm)
- Speaker type (executive, analyst, operator)

### Statements (transcript_statements)
- Sequential order of remarks
- Speaker, text content, and timestamp
- Sentiment analysis (positive/negative/neutral)
- Key topics mentioned
- Statement type (prepared_remarks, qa_response, question)

### Q&A Pairs (transcript_qa_pairs)
- Analyst questions paired with management answers
- Question/answer timestamps and speakers
- Topics covered
- Sentiment scores

### Topics (transcript_topics)
- Key discussion themes
- Topic descriptions and frequency
- Sentiment analysis per topic
- Related speakers

### Guidance (transcript_guidance)
- Metric name and guidance type
- Value, range (low/high), and unit
- Time period and confidence level
- Status (new, reaffirmed, revised)

### Metrics (transcript_metrics)
- Financial metrics mentioned
- Metric values and periods
- Comparison to prior periods
- Growth rates and trends

### Deals (transcript_deals)
- M&A announcements
- Strategic partnerships
- Deal size, status, and expected close date
- Strategic rationale

### AI-Generated Insights (earnings_call_insights)
- Investment thesis and recommendation
- Key takeaways and risk factors
- Competitive positioning
- Management quality assessment
- Valuation considerations

## API Endpoints

### Upload Earnings Transcript
```bash
POST /reports
Content-Type: multipart/form-data

# Form data
file: earnings_transcript.pdf
document_type: earnings_transcript
```

### Get Transcript Metadata
```bash
GET /reports/{report_id}/earnings-transcript

# Returns
{
  "id": "uuid",
  "company_name": "Acme Corp",
  "event_type": "Q3 2024 Earnings Call",
  "event_date": "2024-10-25",
  "fiscal_period": "Q3 2024",
  "call_duration_minutes": 60,
  "prepared_remarks_summary": "...",
  "qa_summary": "..."
}
```

### Get Speakers
```bash
GET /reports/{report_id}/transcript-speakers

# Returns list of speakers
[
  {
    "speaker_name": "John Smith",
    "speaker_role": "CEO",
    "title": "Chief Executive Officer",
    "affiliation": "Acme Corp",
    "speaker_type": "executive"
  },
  ...
]
```

### Get Statements
```bash
GET /reports/{report_id}/transcript-statements

# Returns all statements in sequential order
[
  {
    "speaker_name": "John Smith",
    "text_content": "Thank you for joining us today...",
    "ordinal": 1,
    "sentiment": "positive",
    "topics": ["earnings_results", "guidance"],
    "statement_type": "prepared_remarks"
  },
  ...
]
```

### Get Q&A Pairs
```bash
GET /reports/{report_id}/transcript-qa-pairs

# Returns question-answer pairs
[
  {
    "analyst_name": "Jane Analyst",
    "analyst_firm": "Goldman Sachs",
    "question_text": "Can you comment on margin trends?",
    "answer_text": "We're seeing margin expansion...",
    "topics": ["margins", "profitability"],
    "question_sentiment": "neutral",
    "answer_sentiment": "positive"
  },
  ...
]
```

### Get Topics
```bash
GET /reports/{report_id}/transcript-topics

# Returns key discussion topics
[
  {
    "topic_name": "Revenue Growth",
    "description": "Discussion of revenue drivers and trends",
    "frequency": 15,
    "sentiment": "positive",
    "speakers": ["CEO", "CFO"]
  },
  ...
]
```

### Get Guidance
```bash
GET /reports/{report_id}/transcript-guidance

# Returns forward-looking guidance
[
  {
    "metric_name": "Revenue",
    "guidance_type": "full_year",
    "guidance_value": "1.5B",
    "guidance_range_low": "1.45B",
    "guidance_range_high": "1.55B",
    "unit": "USD",
    "time_period": "FY 2024",
    "is_new": true,
    "confidence_level": "high"
  },
  ...
]
```

### Get Metrics
```bash
GET /reports/{report_id}/transcript-metrics

# Returns financial metrics mentioned
[
  {
    "metric_name": "EBITDA",
    "current_value": 450.0,
    "prior_value": 380.0,
    "growth_rate": 18.4,
    "unit": "million USD",
    "period_label": "Q3 2024"
  },
  ...
]
```

### Get Deals
```bash
GET /reports/{report_id}/transcript-deals

# Returns announced transactions
[
  {
    "deal_name": "Acquisition of TechCo",
    "deal_type": "acquisition",
    "counterparty": "TechCo Inc.",
    "deal_size": 500.0,
    "deal_size_unit": "million USD",
    "status": "pending",
    "expected_close_date": "2024-12-31",
    "strategic_rationale": "Expand into AI market"
  },
  ...
]
```

### Generate AI Insights
```bash
POST /earnings-transcripts/{transcript_id}/generate-insights

# Triggers AI analysis to generate investment insights
# Returns job status
{
  "status": "processing",
  "message": "Generating insights..."
}
```

### Get AI Insights
```bash
GET /earnings-transcripts/{transcript_id}/insights

# Returns AI-generated investment analysis
{
  "overall_sentiment": "positive",
  "investment_recommendation": "BUY",
  "confidence_score": 8.5,
  "key_takeaways": [
    "Strong revenue growth exceeding guidance",
    "Margin expansion driven by operational efficiency",
    "New product launches gaining traction"
  ],
  "risk_factors": [
    "Competitive pressure in core market",
    "Macro economic headwinds"
  ],
  "opportunities": [...],
  "competitive_positioning": "...",
  "management_quality_assessment": "...",
  "financial_health_assessment": "...",
  "growth_prospects": "...",
  "valuation_considerations": "..."
}
```

## Use Cases

### 1. Investment Research
- Quickly extract key insights from earnings calls
- Track guidance changes over time
- Analyze management tone and sentiment
- Compare metrics across quarters

### 2. Competitive Intelligence
- Monitor competitor earnings calls
- Track strategic initiatives and deals
- Identify emerging trends and topics

### 3. Portfolio Management
- Get AI-generated investment recommendations
- Monitor risk factors and opportunities
- Track financial metrics and guidance

### 4. Compliance & Reporting
- Archive earnings call transcripts
- Extract specific metrics for reports
- Track forward-looking statements

## Processing Workflow

```mermaid
graph LR
    A[Upload PDF] --> B[Gemini Extraction]
    B --> C[Parse Transcript]
    C --> D[Store in PostgreSQL]
    D --> E[Generate AI Insights]
    E --> F[View via API/Frontend]
```

1. **Upload**: POST transcript PDF with `document_type=earnings_transcript`
2. **Extraction**: Gemini AI parses the transcript structure
3. **Storage**: Data stored in relational tables
4. **Insights**: Optional AI analysis generates investment insights
5. **Retrieval**: Access via dedicated endpoints

## Data Models

### EarningsTranscript
Core metadata about the earnings call

### TranscriptSpeaker
Individual participants (executives, analysts)

### TranscriptStatement
Sequential remarks with sentiment analysis

### TranscriptQAPair
Question-answer pairs from Q&A session

### TranscriptTopic
Key discussion themes and frequency

### TranscriptGuidance
Forward-looking statements and projections

### TranscriptMetric
Financial metrics mentioned during call

### TranscriptDeal
Announced M&A and strategic transactions

### EarningsCallInsight
AI-generated investment analysis and recommendations

## Example: Full Workflow

```bash
# 1. Upload transcript
curl -X POST "http://localhost:8001/reports" \
  -F "file=@q3_2024_earnings.pdf" \
  -F "document_type=earnings_transcript"

# Response: {"report_id": "abc-123", "status": "completed"}

# 2. Get transcript metadata
curl "http://localhost:8001/reports/abc-123/earnings-transcript"

# 3. Get all Q&A pairs
curl "http://localhost:8001/reports/abc-123/transcript-qa-pairs"

# 4. Get guidance
curl "http://localhost:8001/reports/abc-123/transcript-guidance"

# 5. Generate AI insights
curl -X POST "http://localhost:8001/earnings-transcripts/xyz-456/generate-insights"

# 6. Get insights
curl "http://localhost:8001/earnings-transcripts/xyz-456/insights"
```

## Performance Considerations

- **Processing time**: 2-5 minutes for typical 20-30 page transcript
- **AI insights**: Additional 1-2 minutes for insight generation
- **Storage**: ~500KB-2MB per transcript (depending on length)
- **Caching**: Insights are cached and not regenerated on every request

## Troubleshooting

### Transcript Not Parsing
- Ensure PDF is text-based (not scanned image)
- Check PDF is a valid earnings call transcript
- Verify Gemini API quota is not exceeded

### Missing Q&A Pairs
- Some transcripts may not have clear Q&A structure
- AI does best-effort pairing of questions and answers
- Check `transcript-statements` for raw content

### Insights Generation Fails
- Ensure transcript was successfully parsed first
- Check Gemini API logs for errors
- Retry generation after a few minutes

## Related Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) - Overall system architecture
- [README.md](README.md) - Getting started guide
- [API Documentation](http://localhost:8001/docs) - Interactive API docs
