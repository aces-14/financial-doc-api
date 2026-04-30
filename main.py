from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
import time
import re
from typing import Optional

from model import (
    AnalysisResponse, ErrorResponse,
    Transaction, FinancialSummary,
    CategoryBreakdown, AnomalyReport
)
from extractor import (
    extract_text_from_pdf, detect_bank,
    extract_account_holder, extract_statement_period,
    extract_transactions
)
from classifier import categorize_transactions
from analyzer import (
    calculate_summary, calculate_category_breakdown,
    detect_anomalies, generate_insights
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('api.log')
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Financial Document Intelligence API",
    description="""
    An AI-powered API that extracts and analyzes financial transactions
    from bank statement PDFs.

    ## Features
    - Extract transactions from PDF bank statements
    - Categorize transactions automatically
    - Calculate financial summaries and savings rates
    - Detect anomalous transactions
    - Generate actionable financial insights
    - Handle password-protected PDFs

    ## Supported Banks
    BDO, BPI, Metrobank, UnionBank, Security Bank, RCBC,
    Landbank, PNB and more.

    ## Usage
    POST /analyze — Upload a PDF bank statement for analysis
    POST /analyze-protected — Upload a password-protected PDF
    GET /health — Check API health status
    """,
    version="1.0.0"
)

# CORS middleware — allows the API to be called from browsers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"Request started: {request.method} {request.url.path}")
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    logger.info(
        f"Request completed: {request.method} {request.url.path} "
        f"- Status: {response.status_code} "
        f"- Duration: {duration:.3f}s"
    )
    return response

def validate_file(file: UploadFile) -> None:
    # Check file extension
    if not file.filename.lower().endswith(".pdf"):
        logger.warning(f"Invalid file type uploaded: {file.filename}")
        raise HTTPException(
            status_code=400,
            detail={
                "error": "Invalid file type",
                "message": "Only PDF files are supported.",
                "received": file.filename,
                "hint": "Please upload a .pdf file"
            }
        )
    
    # Check content type
    if file.content_type and file.content_type != "application/pdf":
        logger.warning(
            f"Invalid content type: {file.content_type}"
        )
        raise HTTPException(
            status_code=400,
            detail={
                "error": "Invalid content type",
                "message": f"Expected application/pdf, "
                           f"got {file.content_type}",
                "hint": "Ensure you are uploading a valid PDF file"
            }
        )

def build_response(
    file,
    text,
    raw_transactions
) -> AnalysisResponse:
    # Extract metadata
    bank_name = detect_bank(text)
    account_holder = extract_account_holder(text)
    statement_period = extract_statement_period(text)

    logger.info(
        f"Detected bank: {bank_name}, "
        f"transactions found: {len(raw_transactions)}"
    )

    # Categorize
    categorized = categorize_transactions(raw_transactions)
    logger.info("Transaction categorization complete.")

    # Detect anomalies
    with_anomalies = detect_anomalies(categorized)
    anomaly_count = sum(
        1 for t in with_anomalies if t.get("is_anomaly")
    )
    logger.info(f"Anomaly detection complete. Found: {anomaly_count}")

    # Calculate summary
    summary_data = calculate_summary(with_anomalies)

    # Category breakdown
    breakdown_data = calculate_category_breakdown(
        with_anomalies,
        summary_data["total_expenses"]
    )

    # Generate insights
    insights = generate_insights(summary_data, breakdown_data)

    # Build anomaly report
    anomalies = [t for t in with_anomalies if t.get("is_anomaly")]

    transactions = [
        Transaction(
            date=t["date"],
            description=t["description"],
            amount=t["amount"],
            transaction_type=t["transaction_type"],
            category=t["category"],
            is_anomaly=t.get("is_anomaly", False),
            anomaly_reason=t.get("anomaly_reason")
        )
        for t in with_anomalies
    ]

    summary = FinancialSummary(**summary_data)
    category_breakdown = [CategoryBreakdown(**b) for b in breakdown_data]
    anomaly_report = AnomalyReport(
        total_anomalies=len(anomalies),
        anomalies=[
            Transaction(
                date=t["date"],
                description=t["description"],
                amount=t["amount"],
                transaction_type=t["transaction_type"],
                category=t["category"],
                is_anomaly=True,
                anomaly_reason=t.get("anomaly_reason")
            )
            for t in anomalies
        ]
    )

    return AnalysisResponse(
        status="success",
        filename=file.filename,
        bank_name=bank_name,
        account_holder=account_holder,
        statement_period=statement_period,
        transactions=transactions,
        summary=summary,
        category_breakdown=category_breakdown,
        anomaly_report=anomaly_report,
        insights=insights
    )

@app.get("/")
def root():
    logger.info("Root endpoint accessed.")
    return {
        "message": "Financial Document Intelligence API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "endpoints": {
            "analyze": "POST /analyze",
            "analyze_protected": "POST /analyze-protected",
            "health": "GET /health"
        }
    }

@app.get("/health")
def health_check():
    logger.info("Health check endpoint accessed.")
    return {
        "status": "healthy",
        "service": "Financial Document Intelligence API",
        "version": "1.0.0",
        "timestamp": time.time()
    }

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_document(file: UploadFile = File(...)):
    logger.info(f"Analyze endpoint called with file: {file.filename}")

    # Input validation
    validate_file(file)

    # Read file
    file_bytes = await file.read()
    if len(file_bytes) == 0:
        logger.error("Empty file uploaded.")
        raise HTTPException(
            status_code=400,
            detail={
                "error": "Empty file",
                "message": "The uploaded file is empty.",
                "hint": "Please upload a valid bank statement PDF"
            }
        )

    logger.info(f"File size: {len(file_bytes) / 1024:.1f} KB")

    # Extract text with fallback
    try:
        text = extract_text_from_pdf(file_bytes)
    except Exception as e:
        error_msg = str(e).lower()

        # Password protection detection
        if "password" in error_msg or "encrypted" in error_msg:
            logger.warning(
                f"Password-protected PDF detected: {file.filename}"
            )
            raise HTTPException(
                status_code=422,
                detail={
                    "error": "Password protected PDF",
                    "message": "This PDF is password-protected.",
                    "hint": "Use the /analyze-protected endpoint "
                            "and provide the password",
                    "endpoint": "/analyze-protected"
                }
            )

        logger.error(f"PDF parsing failed: {str(e)}")
        raise HTTPException(
            status_code=422,
            detail={
                "error": "PDF parsing failed",
                "message": f"Could not parse PDF: {str(e)}",
                "hint": "Ensure the file is a valid, "
                        "non-corrupted PDF bank statement"
            }
        )

    if not text.strip():
        logger.warning(
            f"No text extracted from: {file.filename}"
        )
        raise HTTPException(
            status_code=422,
            detail={
                "error": "No text found",
                "message": "Could not extract text from PDF.",
                "hint": "The file may be a scanned image. "
                        "Text-based PDFs work best with this API.",
                "suggestion": "Try converting the scanned PDF "
                              "using an OCR tool first"
            }
        )

    # Extract transactions
    raw_transactions = extract_transactions(text)

    if not raw_transactions:
        logger.warning(
            f"No transactions found in: {file.filename}"
        )
        raise HTTPException(
            status_code=422,
            detail={
                "error": "No transactions found",
                "message": "Could not detect transactions in document.",
                "hint": "Ensure this is a valid bank statement PDF "
                        "with transaction history",
                "suggestion": "Check that the PDF contains a "
                              "transaction table with dates and amounts"
            }
        )

    return build_response(file, text, raw_transactions)

@app.post("/analyze-protected", response_model=AnalysisResponse)
async def analyze_protected_document(
    file: UploadFile = File(...),
    password: str = ""
):
    logger.info(
        f"Analyze-protected endpoint called "
        f"with file: {file.filename}"
    )

    # Input validation
    validate_file(file)

    if not password:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "Password required",
                "message": "Please provide the PDF password.",
                "hint": "Pass the password as a query parameter: "
                        "?password=yourpassword"
            }
        )

    # Read file
    file_bytes = await file.read()
    if len(file_bytes) == 0:
        raise HTTPException(
            status_code=400,
            detail={
                "error": "Empty file",
                "message": "The uploaded file is empty."
            }
        )

    # Try to extract with password
    try:
        import pdfplumber
        import io
        import pikepdf

        # First decrypt with pikepdf
        try:
            pdf_input = pikepdf.open(
                io.BytesIO(file_bytes),
                password=password
            )
            output_buffer = io.BytesIO()
            pdf_input.save(output_buffer)
            decrypted_bytes = output_buffer.getvalue()
            logger.info("PDF decrypted successfully.")
        except pikepdf.PasswordError:
            logger.warning("Incorrect password provided.")
            raise HTTPException(
                status_code=401,
                detail={
                    "error": "Incorrect password",
                    "message": "The provided password is incorrect.",
                    "hint": "Check your bank statement password "
                            "and try again"
                }
            )

        text = extract_text_from_pdf(decrypted_bytes)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Protected PDF processing failed: {str(e)}")
        raise HTTPException(
            status_code=422,
            detail={
                "error": "Processing failed",
                "message": f"Could not process protected PDF: {str(e)}"
            }
        )

    if not text.strip():
        raise HTTPException(
            status_code=422,
            detail={
                "error": "No text found",
                "message": "Could not extract text after decryption."
            }
        )

    raw_transactions = extract_transactions(text)

    if not raw_transactions:
        raise HTTPException(
            status_code=422,
            detail={
                "error": "No transactions found",
                "message": "No transactions detected after decryption."
            }
        )

    return build_response(file, text, raw_transactions)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )