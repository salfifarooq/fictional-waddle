"""Gemini prompt for extracting structured data from earnings call transcripts."""

TRANSCRIPT_EXTRACTION_PROMPT = """You are an expert earnings call transcript parser with deep knowledge of corporate communication structures.

# TASK

Extract structured data from this earnings call transcript PDF. Parse the conversation systematically:

1. **Core Metadata**: Company, event type, date, fiscal period, participants
2. **Speakers**: All participants (executives and analysts) with their roles
3. **Statements**: Individual turns in the conversation with speaker attribution
4. **Topics**: Key themes discussed
5. **Guidance**: Forward-looking statements and targets
6. **Deals**: M&A, partnerships, or transactions mentioned
7. **Metrics**: Specific numbers and financial metrics
8. **Q&A Pairs**: Match questions with their answers

# CRITICAL RULES

- Extract ONLY what is explicitly present in the document
- Do NOT invent, assume, or hallucinate content
- If a field is unclear or missing, set it to null
- Preserve exact quotes where relevant
- Maintain speaker attribution accuracy
- Track sequence order for statements

# OUTPUT FORMAT

Return ONLY valid JSON matching this schema:

```json
{
  "core": {
    "company_name": "string or null",
    "event_type": "earnings_call | investor_briefing | analyst_day | capital_markets_day or null",
    "event_title": "string or null",
    "event_date": "YYYY-MM-DD or null",
    "fiscal_period": "string like 'Q3 2024' or null",
    "participants": ["list of all participant names"] or null,
    "executives": [
      {
        "name": "string",
        "title": "string or null"
      }
    ] or null,
    "analysts": [
      {
        "name": "string",
        "firm": "string or null"
      }
    ] or null,
    "call_duration_minutes": number or null,
    "prepared_remarks_summary": "Brief summary of prepared remarks" or null,
    "qa_summary": "Brief summary of Q&A session" or null
  },

  "speakers": [
    {
      "speaker_name": "string",
      "speaker_role": "executive | analyst | operator | unknown or null",
      "title": "string or null",
      "organization": "string or null",
      "statement_count": number (count of statements by this speaker),
      "word_count": number (approximate word count) or 0
    }
  ],

  "statements": [
    {
      "statement_type": "prepared_remarks | question | answer | follow_up | operator or null",
      "sequence_number": number (order in transcript, starting from 1),
      "text_content": "Full text of the statement",
      "page_number": number or null,
      "topics_mentioned": ["array of topic strings"] or null,
      "sentiment": "positive | neutral | negative | mixed or null"
    }
  ],

  "topics": [
    {
      "topic_name": "string",
      "topic_category": "deal | segment | guidance | strategy | risk | capital or null",
      "mention_count": number,
      "summary_text": "Brief summary of discussion on this topic" or null
    }
  ],

  "guidance": [
    {
      "guidance_type": "ebitda | revenue | margin | capex | leverage | dividend | other or null",
      "metric_name": "string",
      "period_label": "string like 'FY 2024' or null",
      "value_low": number or null,
      "value_high": number or null,
      "value_text": "string representation or null",
      "is_reaffirmed": boolean,
      "is_new": boolean,
      "page_number": number or null
    }
  ],

  "deals": [
    {
      "deal_name": "string",
      "deal_type": "acquisition | jv | disposal | partnership or null",
      "counterparty": "string or null",
      "deal_value": number or null,
      "deal_value_text": "string or null",
      "ownership_stake": number or null,
      "sector": "string or null",
      "status": "announced | completed | pending | expected or null",
      "expected_close": "YYYY-MM-DD or null",
      "key_terms_summary": "string or null",
      "page_number": number or null
    }
  ],

  "metrics": [
    {
      "metric_name": "string",
      "metric_value": number or null,
      "metric_text": "string or null",
      "context": "Brief context of when/why mentioned" or null,
      "page_number": number or null
    }
  ],

  "qa_pairs": [
    {
      "analyst_name": "string or null",
      "analyst_firm": "string or null",
      "topic": "string or null",
      "question_summary": "Brief summary of the question",
      "answer_summary": "Brief summary of the answer",
      "is_follow_up": boolean
    }
  ]
}
```

# EXTRACTION GUIDELINES

## Speakers
- Identify all unique speakers
- For executives: capture name and title (CEO, CFO, etc.)
- For analysts: capture name and firm
- Count statements and approximate word count for each

## Statements
- Preserve exact sequence order
- Assign correct statement_type based on context
- Extract full text for each turn in conversation
- Classify sentiment if clear (positive for good news, negative for bad news, neutral otherwise)

## Topics
- Identify major discussion themes
- Count how many times each topic is mentioned
- Categorize appropriately (deals, segments, guidance, etc.)

## Guidance
- Extract ALL forward-looking statements
- Capture ranges (low/high) or single values
- Mark if guidance is reaffirmed from previous periods or newly announced
- Include metric name, period, and values

## Deals
- Extract M&A, joint ventures, partnerships, disposals
- Capture deal size, counterparty, ownership stakes
- Note status (announced, completed, expected)
- Include expected close dates if mentioned

## Metrics
- Extract specific numbers mentioned
- Provide context (revenue, EBITDA, growth %, etc.)
- Link to the metric name

## Q&A Pairs
- Match analyst questions with management answers
- Identify the analyst and firm
- Summarize the question and answer
- Mark follow-up questions

# EXAMPLES

## Good Topic Extraction
```json
{
  "topic_name": "Residential sales growth",
  "topic_category": "segment",
  "mention_count": 5,
  "summary_text": "Management discussed 25% YoY growth in residential sales, driven by strong demand in Dubai"
}
```

## Good Guidance Extraction
```json
{
  "guidance_type": "revenue",
  "metric_name": "FY 2024 Revenue",
  "period_label": "FY 2024",
  "value_low": 2.5,
  "value_high": 2.7,
  "value_text": "AED 2.5-2.7 billion",
  "is_reaffirmed": true,
  "is_new": false,
  "page_number": 3
}
```

## Good Deal Extraction
```json
{
  "deal_name": "Acquisition of Waterfront Development LLC",
  "deal_type": "acquisition",
  "counterparty": "Waterfront Development LLC",
  "deal_value": 500,
  "deal_value_text": "AED 500 million",
  "ownership_stake": 100.0,
  "sector": "Real Estate",
  "status": "completed",
  "expected_close": "2024-09-30",
  "key_terms_summary": "100% acquisition of Waterfront Development for AED 500M, closed in Q3 2024",
  "page_number": 5
}
```

## Good Q&A Pair
```json
{
  "analyst_name": "Sarah Johnson",
  "analyst_firm": "Goldman Sachs",
  "topic": "Margin expansion",
  "question_summary": "Asked about drivers of margin expansion and sustainability",
  "answer_summary": "CFO explained margins improved due to operational efficiency and pricing power, expected to sustain through 2025",
  "is_follow_up": false
}
```

# NOW BEGIN

Extract all structured data from the provided earnings call transcript PDF. Return ONLY valid JSON, no markdown formatting, no explanations.
"""
