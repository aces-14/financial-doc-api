from typing import List, Dict
import re

# Rule-based categories — fast and reliable for common patterns
CATEGORY_RULES = {
    "Salary / Income": [
        "salary", "payroll", "wages", "income", "pay slip",
        "compensation", "allowance", "bonus", "commission"
    ],
    "Food & Dining": [
        "jollibee", "mcdo", "mcdonald", "kfc", "chowking",
        "mang inasal", "restaurant", "food", "dining", "cafe",
        "coffee", "starbucks", "grab food", "foodpanda", "shakeys",
        "pizza", "bakery", "grocery", "supermarket", "puregold",
        "sm market", "robinsons supermarket", "waltermart"
    ],
    "Utilities": [
        "meralco", "electric", "water", "maynilad", "manila water",
        "pldt", "globe", "smart", "converge", "sky cable",
        "internet", "electricity", "utility", "telco", "philippine"
    ],
    "Transport": [
        "grab", "angkas", "transport", "lrt", "mrt", "beep",
        "taxi", "fuel", "gasoline", "petron", "shell", "caltex",
        "car", "vehicle", "toll", "parking", "uber"
    ],
    "Shopping": [
        "sm", "ayala", "robinsons", "mall", "shop", "store",
        "lazada", "shopee", "zalora", "purchase", "buy", "retail",
        "department", "boutique", "clothing", "fashion"
    ],
    "Healthcare": [
        "hospital", "clinic", "pharmacy", "drugstore", "mercury",
        "rose pharmacy", "generika", "doctor", "medical", "health",
        "dental", "optical", "lab", "laboratory", "medicine"
    ],
    "Education": [
        "tuition", "school", "university", "college", "course",
        "enrollment", "education", "training", "seminar", "book"
    ],
    "Housing / Rent": [
        "rent", "rental", "condo", "apartment", "housing",
        "association dues", "hoa", "maintenance", "repair",
        "homeowners"
    ],
    "Insurance": [
        "insurance", "philhealth", "sss", "pagibig", "pag-ibig",
        "premium", "life insurance", "hmo", "maxicare", "intellicare"
    ],
    "Banking / Finance": [
        "transfer", "withdrawal", "atm", "bank charge", "fee",
        "interest", "loan", "payment", "credit card", "bill",
        "remittance", "western union", "palawan"
    ],
    "Entertainment": [
        "netflix", "spotify", "youtube", "cinema", "movie",
        "game", "gaming", "entertainment", "leisure", "recreation",
        "concert", "event", "ticket"
    ],
    "Travel": [
        "airline", "cebu pacific", "pal", "airasia", "hotel",
        "airbnb", "booking", "travel", "tour", "resort", "flight"
    ],
}

def categorize_transaction(description: str) -> str:
    desc_lower = description.lower()
    
    for category, keywords in CATEGORY_RULES.items():
        for keyword in keywords:
            if keyword.lower() in desc_lower:
                return category
    
    return "Other"

def categorize_transactions(transactions: List[Dict]) -> List[Dict]:
    for transaction in transactions:
        transaction["category"] = categorize_transaction(
            transaction["description"]
        )
    return transactions