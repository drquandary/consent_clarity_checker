# Consent Clarity Checker

## Overview
This checker rewrites consent forms into plain language and assesses readability. It generates a risk table and tracks changes.

## Setup
Install dependencies using:

```bash
pip install -r requirements.txt
```

Run the development server with:

```bash
uvicorn app.main:app --reload
```

## Test Data
A sample dataset is provided in the `data` folder to help you get started with input formats. You can replace it with your own data.

## Endpoints

### Core API Endpoints
- GET `/` : Basic project info.
- GET `/api/health` : Health check, returns `{ "status": "ok" }`.
- POST `/api/process` : Process request and enrich with CSV lookup.

### Consent Analysis Endpoints
- POST `/api/readability` : Comprehensive readability analysis using multiple metrics.
- POST `/api/rewrite` : Rule-based text simplification with suggestions.
- POST `/api/diff` : Generate unified diff between original and revised text.

### Usage Examples

#### Readability Analysis
```bash
curl -s -X POST http://localhost:8000/api/readability \
  -H 'Content-Type: application/json' \
  -d '{
    "text": "The participant must read and understand the informed consent procedure before we can initiate the research study."
  }'
```

**Response:**
```json
{
  "metrics": {
    "flesch_kincaid_grade": 12.3,
    "flesch_reading_ease": 45.2,
    "average_grade_level": 11.8
  },
  "grade_level": 11.8,
  "suggestions": [
    "Text exceeds recommended 8th grade reading level",
    "Consider breaking long sentences into shorter ones"
  ],
  "text_stats": {
    "word_count": 18,
    "sentence_count": 1,
    "syllable_count": 32
  }
}
```

#### Text Rewriting
```bash
curl -s -X POST http://localhost:8000/api/rewrite \
  -H 'Content-Type: application/json' \
  -d '{
    "text": "The participant must provide informed consent regarding adverse events and procedures.",
    "target_grade_level": 8
  }'
```

**Response:**
```json
{
  "original_text": "The participant must provide informed consent regarding adverse events and procedures.",
  "rewritten_text": "You must provide permission form regarding harmful effects and processes.",
  "suggestions": [
    "Replaced 'participant' with 'you' for direct address",
    "Replaced 'informed consent' with 'permission form'",
    "Replaced 'adverse event' with 'harmful effect'"
  ],
  "changes_made": 3
}
```

#### Diff Generation
```bash
curl -s -X POST http://localhost:8000/api/diff \
  -H 'Content-Type: application/json' \
  -d '{
    "original_text": "The participant must read the informed consent.",
    "revised_text": "You must read the permission form."
  }'
```

**Response:**
```json
{
  "diff": "--- original_consent.txt\n+++ revised_consent.txt\n@@ -1 +1 @@\n-The participant must read the informed consent.\n+You must read the permission form.",
  "additions": 1,
  "deletions": 1,
  "total_changes": 2
}
```

## Contributor Quickstart

```bash
# 1) Create and activate a virtualenv
python3 -m venv .venv && source .venv/bin/activate

# 2) Install dependencies (prefer editable + dev extras)
pip install -U pip
pip install -e .[dev] || pip install -r requirements.txt

# 3) Run the API locally
uvicorn app.main:app --reload

# 4) Run tests and checks
pytest -q
black . && isort . && flake8 app tests && mypy app

# 5) Commit using Conventional Commits
# e.g., feat: add readability endpoint with grade level
```
