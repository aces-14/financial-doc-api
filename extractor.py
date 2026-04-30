import pdfplumber
import re
from typing import List, Dict, Optional
import io

def extract_text_from_pdf(file_bytes: bytes) -> str:
    text = ""
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def detect_bank(text: str) -> Optional[str]:
    banks = {
        "BDO": ["BDO", "Banco de Oro"],
        "BPI": ["BPI", "Bank of the Philippine Islands"],
        "Metrobank": ["Metrobank", "Metropolitan Bank"],
        "UnionBank": ["UnionBank", "Union Bank"],
        "Security Bank": ["Security Bank"],
        "RCBC": ["RCBC", "Rizal Commercial"],
        "Landbank": ["Landbank", "Land Bank"],
        "PNB": ["PNB", "Philippine National Bank"],
    }
    text_upper = text.upper()
    for bank, keywords in banks.items():
        for keyword in keywords:
            if keyword.upper() in text_upper:
                return bank
    return "Unknown Bank"

def extract_account_holder(text: str) -> Optional[str]:
    patterns = [
        r"Account\s+Name[:\s]+([A-Z\s]+)",
        r"Name[:\s]+([A-Z\s]{5,40})",
        r"Account\s+Holder[:\s]+([A-Z\s]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            name = match.group(1).strip()
            if len(name) > 3:
                return name
    return None

def extract_statement_period(text: str) -> Optional[str]:
    patterns = [
        r"Statement\s+Period[:\s]+([A-Za-z0-9\s,/-]+)",
        r"Period[:\s]+([A-Za-z]+\s+\d{1,2}[,\s]+\d{4})",
        r"(\w+\s+\d{4})\s+to\s+(\w+\s+\d{4})",
        r"From[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{4})\s+To[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{4})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(0).strip()
    return None

def parse_amount(amount_str: str) -> float:
    cleaned = amount_str.replace(",", "").replace(" ", "")
    try:
        return float(cleaned)
    except ValueError:
        return 0.0

def extract_transactions(text: str) -> List[Dict]:
    transactions = []

    # Pattern 1 — date, description, amount format
    pattern1 = re.compile(
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\s+'
        r'([A-Za-z0-9\s\*\-\#\.\/\,]+?)\s+'
        r'([\d,]+\.\d{2})\s*'
        r'(CR|DR|credit|debit)?',
        re.IGNORECASE
    )

    # Pattern 2 — date, description, debit, credit format
    pattern2 = re.compile(
        r'(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*\s+\d{2,4})\s+'
        r'([A-Za-z0-9\s\*\-\#\.\/\,]+?)\s+'
        r'([\d,]+\.\d{2})',
        re.IGNORECASE
    )

    for pattern in [pattern1, pattern2]:
        matches = pattern.findall(text)
        for match in matches:
            date_str = match[0].strip()
            description = match[1].strip()
            amount_str = match[2].strip()
            type_indicator = match[3].strip() if len(match) > 3 else ""

            if len(description) < 3:
                continue

            amount = parse_amount(amount_str)
            if amount == 0:
                continue

            # Determine transaction type
            cr_keywords = ['CR', 'CREDIT', 'DEPOSIT', 'SALARY',
                          'TRANSFER IN', 'INTEREST']
            dr_keywords = ['DR', 'DEBIT', 'WITHDRAWAL', 'PAYMENT',
                          'PURCHASE', 'TRANSFER OUT']

            transaction_type = "debit"
            desc_upper = description.upper()
            type_upper = type_indicator.upper()

            if any(k in type_upper for k in cr_keywords) or \
               any(k in desc_upper for k in ['SALARY', 'PAYROLL',
                                              'INTEREST CREDIT']):
                transaction_type = "credit"
            elif any(k in type_upper for k in dr_keywords):
                transaction_type = "debit"

            transactions.append({
                "date": date_str,
                "description": description,
                "amount": amount,
                "transaction_type": transaction_type
            })

    # Remove duplicates
    seen = set()
    unique_transactions = []
    for t in transactions:
        key = f"{t['date']}_{t['description']}_{t['amount']}"
        if key not in seen:
            seen.add(key)
            unique_transactions.append(t)

    return unique_transactions