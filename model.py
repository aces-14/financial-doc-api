from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class Transaction(BaseModel):
    date: str
    description: str
    amount: float
    transaction_type: str  # credit or debit
    category: str
    is_anomaly: bool = False
    anomaly_reason: Optional[str] = None

class FinancialSummary(BaseModel):
    total_income: float
    total_expenses: float
    net_savings: float
    savings_rate: float
    largest_expense: float
    largest_expense_description: str
    transaction_count: int
    average_transaction: float

class CategoryBreakdown(BaseModel):
    category: str
    total_amount: float
    transaction_count: int
    percentage: float

class AnomalyReport(BaseModel):
    total_anomalies: int
    anomalies: List[Transaction]

class AnalysisResponse(BaseModel):
    status: str
    filename: str
    bank_name: Optional[str]
    account_holder: Optional[str]
    statement_period: Optional[str]
    transactions: List[Transaction]
    summary: FinancialSummary
    category_breakdown: List[CategoryBreakdown]
    anomaly_report: AnomalyReport
    insights: List[str]

class ErrorResponse(BaseModel):
    status: str
    message: str