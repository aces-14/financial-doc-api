# Financial Document Intelligence API

An AI-powered REST API that extracts and analyzes financial transactions 
from bank statement PDFs.

## Features
- Extract transactions from PDF bank statements automatically
- Categorize transactions (Food, Transport, Utilities, Shopping, etc.)
- Calculate financial summaries — income, expenses, savings rate
- Detect anomalous transactions — duplicates, large amounts, round numbers
- Handle password-protected PDFs
- Generate actionable financial insights
- Full input validation with detailed error messages
- Request logging for monitoring and debugging

## Tech Stack
- **FastAPI** — REST API framework with automatic Swagger documentation
- **pdfplumber** — PDF text and table extraction
- **pikepdf** — Password-protected PDF handling
- **Pydantic** — Data validation and serialization
- **Docker** — Containerization for consistent deployment
- **Python 3.11**

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | API info and available endpoints |
| GET | /health | Health check |
| POST | /analyze | Analyze a bank statement PDF |
| POST | /analyze-protected | Analyze a password-protected PDF |

## Quick Start

### Run locally
```bash
git clone https://github.com/aces-14/financial-doc-api
cd financial-doc-api
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Run with Docker
```bash
docker pull ace264/financial-doc-api
docker run -p 8000:8000 ace264/financial-doc-api
```

### API Documentation
Visit `http://localhost:8000/docs` for interactive Swagger UI.

## Sample Request

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@bank_statement.pdf"
```

## Sample Response

```json
{
  "status": "success",
  "bank_name": "BDO",
  "account_holder": "JUAN DELA CRUZ",
  "summary": {
    "total_income": 60000.00,
    "total_expenses": 31456.00,
    "net_savings": 28544.00,
    "savings_rate": 47.57
  },
  "anomaly_report": {
    "total_anomalies": 2,
    "anomalies": [...]
  },
  "insights": [
    "Excellent savings rate of 47.57%",
    "Largest spending category: Banking / Finance at 31.8%"
  ]
}
```

## Limitations
- Works best on text-based PDFs — scanned image PDFs require OCR preprocessing
- Transaction extraction accuracy varies by bank format
- Tested primarily on Philippine bank statement formats
- Production deployment would require bank-specific parsers

## Future Improvements
- OCR support for scanned PDFs using Tesseract
- Bank-specific parsers for BDO, BPI, Metrobank
- Database storage for historical analysis
- Authentication and API key management
- Async processing with job queue for large files

---
Built by Reynald Ace Pilpil · Portfolio project demonstrating FastAPI, 
Docker, and document intelligence