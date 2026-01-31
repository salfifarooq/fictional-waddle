# OpenAI Migration Guide

## Overview

The Financial Document Intelligence Platform has been migrated from **Google Gemini** to **OpenAI GPT** for document processing and extraction. This guide documents all changes made and provides instructions for using the new OpenAI-based system.

## Summary of Changes

### 1. Dependencies
- **Removed**: `google-generativeai>=0.3.0`
- **Added**: `openai>=1.12.0`

### 2. Configuration (`app/config.py`)
**Removed:**
- `google_api_key` (GOOGLE_API_KEY)
- `gemini_model_id` (GEMINI_MODEL_ID)

**Added:**
- `openai_api_key` (OPENAI_API_KEY) - Required
- `openai_model` (OPENAI_MODEL) - Default: "gpt-4o-mini"
- `openai_base_url` (OPENAI_BASE_URL) - Optional, for proxies
- `llm_max_tokens` (LLM_MAX_TOKENS) - Default: 4000
- `llm_temperature` (LLM_TEMPERATURE) - Default: 0.1
- `llm_max_doc_chars` (LLM_MAX_DOC_CHARS) - Default: 400000

### 3. Core Client Module
- **File renamed**: `app/gemini_client.py` → `app/openai_client.py`
- **Implementation**: Rewritten to use OpenAI Chat Completions API
- **Key differences**:
  - OpenAI doesn't have native PDF support like Gemini
  - Currently uses placeholder for PDF text extraction
  - Uses `client.chat.completions.create()` instead of Gemini's API
  - Supports JSON response format for compatible models
  - Maintains same interface: `process_annual_report()`, `extract_annual_report_data()`

### 4. Environment Files
- `.env.example` - Updated with OpenAI configuration
- `docker/.env` - Updated with placeholder OpenAI key

### 5. Docker Configuration
- `docker/docker-compose.yml` - Updated environment variables for all services
- `docker/Dockerfile` - No changes needed (dependency updated in requirements.txt)

### 6. Documentation
- `README.md` - Updated with OpenAI instructions and prerequisites

## Migration Steps for Users

### Step 1: Get OpenAI API Key
1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create an account or sign in
3. Generate a new API key
4. Copy the key (starts with `sk-`)

### Step 2: Update Environment Configuration
Edit your `.env` file:

```bash
# Replace Gemini configuration with OpenAI
OPENAI_API_KEY=sk-your-actual-openai-api-key
OPENAI_MODEL=gpt-4o-mini  # or gpt-4o, gpt-4-turbo

# Optional tuning parameters
LLM_MAX_TOKENS=4000
LLM_TEMPERATURE=0.1
LLM_MAX_DOC_CHARS=400000

# Keep existing database settings
POSTGRES_PASSWORD=your-secure-password
```

### Step 3: Rebuild Docker Containers
```bash
cd docker
docker compose down
docker compose build
docker compose up -d
```

### Step 4: Verify Migration
```bash
# Check API health
curl http://localhost:8001/health

# Check logs
docker compose logs -f api

# Test with a document upload
curl -X POST "http://localhost:8001/reports?document_type=annual_report" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/report.pdf"
```

## API Behavior

### Unchanged
- All REST endpoints remain the same
- Request/response formats unchanged
- Database schema unchanged
- Prompt management system works identically
- Company-specific prompt customization still supported

### Changed
- **LLM Provider**: OpenAI GPT instead of Google Gemini
- **Model Options**:
  - `gpt-4o-mini` (recommended, cost-effective)
  - `gpt-4o` (higher quality, more expensive)
  - `gpt-4-turbo` (fast, balanced)
  - `gpt-3.5-turbo` (legacy, cheaper)
- **Token Limits**: Configurable via `LLM_MAX_TOKENS`
- **Temperature**: Configurable via `LLM_TEMPERATURE`

## Cost Considerations

### Gemini vs OpenAI Pricing (as of 2025)
- **Gemini 2.5 Pro**: ~$0.0025/1K input tokens
- **GPT-4o-mini**: ~$0.00015/1K input tokens (cheaper)
- **GPT-4o**: ~$0.005/1K input tokens (more expensive)

**Recommendation**: Start with `gpt-4o-mini` for cost-effective processing.

## Known Limitations

### PDF Processing
OpenAI's GPT models don't natively support PDF input like Gemini does. The current implementation includes a placeholder for PDF text extraction.

**To fully enable PDF processing, add:**

```python
# Option 1: Use pdfplumber
import pdfplumber
with pdfplumber.open(pdf_path) as pdf:
    text = "\n".join(page.extract_text() for page in pdf.pages)

# Option 2: Use PyPDF2
import PyPDF2
with open(pdf_path, 'rb') as file:
    reader = PyPDF2.PdfReader(file)
    text = "\n".join(page.extract_text() for page in reader.pages)
```

Add the chosen library to `requirements.txt`:
```
pdfplumber>=0.10.0  # or
PyPDF2>=3.0.0
```

## Prompt Compatibility

All existing prompts in the database continue to work with OpenAI. The prompts are LLM-agnostic and designed for structured extraction.

### Per-Company Customization
The prompt management system remains unchanged:
- Company-specific prompts
- Version control
- Fallback to global prompts
- All accessible via REST API

## Troubleshooting

### "OPENAI_API_KEY is required"
**Solution**: Ensure `.env` file has valid OpenAI API key.

### "Invalid API key"
**Solution**:
1. Verify key starts with `sk-`
2. Check key hasn't expired on OpenAI platform
3. Ensure you have billing enabled

### "Model not found"
**Solution**: Check `OPENAI_MODEL` is one of:
- `gpt-4o-mini`
- `gpt-4o`
- `gpt-4-turbo`
- `gpt-3.5-turbo`

### "Rate limit exceeded"
**Solution**:
1. Reduce `LLM_MAX_TOKENS`
2. Increase `LLM_TEMPERATURE` slightly
3. Wait and retry
4. Upgrade OpenAI plan

### JSON Parsing Errors
**Solution**: The system includes automatic JSON repair. If issues persist:
1. Check prompt customizations
2. Reduce `LLM_MAX_DOC_CHARS`
3. Use `gpt-4o` instead of `gpt-4o-mini`

## Performance Comparison

| Metric | Gemini 2.5 Pro | GPT-4o-mini | GPT-4o |
|--------|----------------|-------------|---------|
| Speed | Fast | Very Fast | Fast |
| Cost | Medium | Very Low | High |
| Quality | Excellent | Good | Excellent |
| Context | 1M+ tokens | 128K tokens | 128K tokens |

## Rollback (if needed)

If you need to revert to Gemini:

1. Restore backup of `app/gemini_client.py`
2. Update `requirements.txt`: Replace `openai` with `google-generativeai`
3. Update `.env`: Replace `OPENAI_*` with `GOOGLE_API_KEY` and `GEMINI_MODEL_ID`
4. Update `docker/docker-compose.yml` environment variables
5. Rebuild and restart containers

## Support

For issues or questions:
1. Check OpenAI status: https://status.openai.com/
2. Review OpenAI docs: https://platform.openai.com/docs
3. Check application logs: `docker compose logs -f api`
4. Verify database migrations: `docker compose run --rm migrations alembic current`

## Next Steps

1. Add proper PDF text extraction library (pdfplumber recommended)
2. Test with your document types
3. Fine-tune `LLM_TEMPERATURE` and `LLM_MAX_TOKENS` for your use case
4. Monitor costs on OpenAI dashboard
5. Customize prompts per company as needed

## Changelog

**2025-01-10**
- Migrated from Google Gemini to OpenAI GPT
- Added configurable LLM parameters
- Updated all documentation
- Maintained backward compatibility for API endpoints
- Preserved database schema and prompt management system
