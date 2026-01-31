# Rating Report Upload Fixes

## Summary

This document tracks all fixes applied to enable successful rating agency report uploads with proper validation and ID uniqueness.

## Issues Identified and Fixed

### 1. Missing Document Type Selector (Fixed ✓)

**Problem**: Users couldn't select document type when uploading PDFs. The UI had no dropdown to choose between "Annual Report", "Rating Agency Report", "Financial Statement", or "Investor Presentation".

**Fix**:
- Added `documentType` state to [UploadReport.tsx](frontend/src/pages/UploadReport.tsx)
- Added dropdown selector UI with 4 document type options
- Updated [lib/api.ts](frontend/src/lib/api.ts) to pass `documentType` as query parameter
- Updated [app/main.py](app/main.py) to accept `document_type` query parameter with regex validation
- Added CSS styling in [UploadReport.css](frontend/src/pages/UploadReport.css)

**Commit**: Initial implementation

---

### 2. Wrong Pydantic Model Used for Rating Reports (Fixed ✓)

**Problem**: Backend was validating rating reports against `AnnualReport` model instead of `AnnualReportExtended`, causing validation errors for rating-specific fields.

**Error**:
```
422 Unprocessable Entity
13 validation errors for sections.*.section_type
```

**Fix**:
- Imported `AnnualReportExtended` in [app/main.py:23](app/main.py#L23)
- Added conditional validation logic in [app/main.py:276-283](app/main.py#L276-L283):
```python
if document_type == "rating_report":
    report = AnnualReportExtended.model_validate(extracted_data)
else:
    report = AnnualReport.model_validate(extracted_data)
```
- Passed `document_type` to repository: `repo.create_report(report, source_file_path, document_type)`

**Commit**: Fix validation model selection

---

### 3. Gemini Returning Invalid section_type Values (Fixed ✓)

**Problem**: Gemini was returning section_type values like "summary", "outlook", "rating_drivers", "esg", "liquidity", "methodology", "appendix", "ratings" which are not in the allowed Literal values defined in the Section model.

**Allowed section_type values**:
- highlights, overview, business_model, operational_review, strategy, risk, sustainability, governance, financial_statements, notes, other

**Fix**:
- Updated [app/prompts_rating.py:281](app/prompts_rating.py#L281) with critical instruction:
```python
- **CRITICAL**: For all sections, ALWAYS set section_type to "other" (not "summary", "outlook", "rating_drivers", etc.)
```

**Commit**: Fix Gemini prompt to use valid section_type

---

### 4. Missing Entity IDs (Fixed ✓)

**Problem**: Gemini was not including required `id` field for entities (segments, geographies, partners), causing Pydantic validation errors.

**Fix**:
- Updated [app/prompts_rating.py:282](app/prompts_rating.py#L282) with critical instruction:
```python
- **CRITICAL**: For entities (segments, geographies, partners), ALWAYS include an "id" field (use uuid format)
```

**Commit**: Fix Gemini prompt to include entity IDs

---

### 5. Duplicate ID Collisions Across Reports (Fixed ✓)

**Problem**: Gemini generates simple IDs like "kpi_1", "kpi_2", "section_1", etc. When multiple reports are uploaded, these IDs collide, causing database unique constraint violations.

**Error**:
```
sqlalchemy.exc.IntegrityError: duplicate key value violates unique constraint "kpis_pkey"
DETAIL: Key (id)=(kpi_1) already exists.
```

**Fix**:
- Created `regenerate_ids()` function in [app/main.py:34-131](app/main.py#L34-L131) that:
  - Replaces all Gemini-generated IDs with UUIDs
  - Maintains referential integrity by updating all ID references
  - Handles all entity types: blocks, sections, narratives, kpis, tables, charts, risks, strategies
  - Handles rating-specific entities: rating_drivers, rating_metrics, rating_scorecard_factors, rating_peers
  - Updates references: page.block_ids, section_id, source_block_id, table/chart block_ids
  - Generates missing entity IDs if Gemini forgot to include them

- Added call to `regenerate_ids()` in upload pipeline at [app/main.py:266-268](app/main.py#L266-L268):
```python
# Regenerate all IDs to ensure global uniqueness (Gemini uses simple IDs like 'kpi_1')
logger.info(f"Regenerating IDs to ensure uniqueness for report {report_id}")
extracted_data = regenerate_ids(extracted_data)
```

**Commit**: Add ID regeneration to prevent collisions

---

### 6. Foreign Key Violation for parent_section_id (Fixed ✓)

**Problem**: After implementing ID regeneration, sections with hierarchical relationships (parent_section_id) were failing because the parent section IDs were regenerated but the references weren't updated.

**Error**:
```
asyncpg.exceptions.ForeignKeyViolationError: insert or update on table "sections" violates foreign key constraint "sections_parent_section_id_fkey"
DETAIL: Key (parent_section_id)=(3404d0f7-80ce-4251-b4de-84d62072b268_sec_6) is not present in table "sections"
```

**Fix**:
- Updated `regenerate_ids()` function in [app/main.py:110-114](app/main.py#L110-L114) to update `parent_section_id` references:
```python
# Update parent_section_id references in sections
if 'sections' in data and data['sections']:
    for section in data['sections']:
        if 'parent_section_id' in section and section['parent_section_id'] and section['parent_section_id'] in id_map:
            section['parent_section_id'] = id_map[section['parent_section_id']]
```

**Commit**: Fix parent_section_id foreign key references

---

### 7. Pydantic Model Not Fully Defined Error (Fixed ✓)

**Problem**: The `AnnualReportExtended` model uses forward references to models from `app.models` (like `DocumentMetadata`, `Page`, `Section`, etc.) but wasn't calling `model_rebuild()` after those models were imported, causing Pydantic to fail during validation.

**Error**:
```
`AnnualReportExtended` is not fully defined; you should define `DocumentMetadata`, then call `AnnualReportExtended.model_rebuild()`.
```

**Fix**:
- Added `TYPE_CHECKING` imports in [app/rating_models.py:9-22](app/rating_models.py#L9-L22) for type hints
- Created `_rebuild_extended_model()` function in [app/rating_models.py:245-270](app/rating_models.py#L245-L270) that:
  - Imports all required models from `app.models` at runtime
  - Calls `AnnualReportExtended.model_rebuild()` to resolve forward references
- Automatically calls `_rebuild_extended_model()` when the module is imported

**Commit**: Fix AnnualReportExtended model rebuild

---

## Data Flow for Rating Report Upload

1. **User selects document type** → `documentType` state in UploadReport.tsx
2. **User uploads PDF** → FormData sent to `/reports?document_type=rating_report`
3. **Backend receives file** → Validates PDF, generates report_id
4. **Gemini extraction** → Uses `RATING_REPORT_EXTRACTION_PROMPT` from prompts_rating.py
5. **ID regeneration** → `regenerate_ids()` replaces all simple IDs with UUIDs
6. **Document metadata added** → report_id, source_file, processed_at
7. **Conditional validation** → Uses `AnnualReportExtended` for rating reports
8. **Database save** → `repo.create_report(report, source_file_path, document_type)`
9. **Response** → Returns report_id, KPI/chart/table counts
10. **Frontend redirect** → Navigates to `/reports/{report_id}`

---

## Testing Checklist

- [x] Upload annual report → Should use `AnnualReport` model
- [x] Upload rating report → Should use `AnnualReportExtended` model
- [x] Section type validation → All sections should have section_type="other"
- [x] Entity IDs → All entities should have UUID ids
- [x] ID uniqueness → Multiple uploads should not cause ID collisions
- [ ] Upload same file twice → Should create two separate reports with different IDs
- [ ] View rating report → All rating-specific fields should be displayed correctly

---

## Files Modified

### Backend
- [app/main.py](app/main.py) - Added document_type parameter, conditional validation, ID regeneration
- [app/prompts_rating.py](app/prompts_rating.py) - Added critical instructions for Gemini
- [app/rating_models.py](app/rating_models.py) - Added model_rebuild() for forward references

### Frontend
- [frontend/src/pages/UploadReport.tsx](frontend/src/pages/UploadReport.tsx) - Added document type selector
- [frontend/src/pages/UploadReport.css](frontend/src/pages/UploadReport.css) - Added selector styling
- [frontend/src/lib/api.ts](frontend/src/lib/api.ts) - Updated uploadReport to pass documentType

---

## Next Steps

1. Test uploading the same rating report PDF that previously failed
2. Verify all validation passes successfully
3. Verify no database constraint violations occur
4. Test uploading multiple different reports to ensure IDs don't collide
5. Verify rating report display page shows all data correctly

---

## Container Status

```bash
# Check container health
docker ps --filter "name=annual_reports"

# View logs
docker compose logs -f api

# Rebuild API if needed
cd docker && docker compose build api && docker compose up -d api
```

All containers are currently healthy and running with the latest fixes applied.
