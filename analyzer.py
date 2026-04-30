from typing import List, Dict, Tuple
import statistics
from collections import defaultdict

def calculate_summary(transactions: List[Dict]) -> Dict:
    if not transactions:
        return {
            "total_income": 0,
            "total_expenses": 0,
            "net_savings": 0,
            "savings_rate": 0,
            "largest_expense": 0,
            "largest_expense_description": "N/A",
            "transaction_count": 0,
            "average_transaction": 0
        }

    credits = [t for t in transactions if t["transaction_type"] == "credit"]
    debits = [t for t in transactions if t["transaction_type"] == "debit"]

    total_income = sum(t["amount"] for t in credits)
    total_expenses = sum(t["amount"] for t in debits)
    net_savings = total_income - total_expenses
    savings_rate = (net_savings / total_income * 100) if total_income > 0 else 0

    largest_debit = max(debits, key=lambda x: x["amount"]) if debits else None
    largest_expense = largest_debit["amount"] if largest_debit else 0
    largest_expense_desc = largest_debit["description"] if largest_debit else "N/A"

    all_amounts = [t["amount"] for t in transactions]
    avg_transaction = statistics.mean(all_amounts) if all_amounts else 0

    return {
        "total_income": round(total_income, 2),
        "total_expenses": round(total_expenses, 2),
        "net_savings": round(net_savings, 2),
        "savings_rate": round(savings_rate, 2),
        "largest_expense": round(largest_expense, 2),
        "largest_expense_description": largest_expense_desc,
        "transaction_count": len(transactions),
        "average_transaction": round(avg_transaction, 2)
    }

def calculate_category_breakdown(transactions: List[Dict],
                                  total_expenses: float) -> List[Dict]:
    category_totals = defaultdict(lambda: {"total": 0, "count": 0})

    for t in transactions:
        if t["transaction_type"] == "debit":
            cat = t["category"]
            category_totals[cat]["total"] += t["amount"]
            category_totals[cat]["count"] += 1

    breakdown = []
    for category, data in category_totals.items():
        percentage = (data["total"] / total_expenses * 100) \
            if total_expenses > 0 else 0
        breakdown.append({
            "category": category,
            "total_amount": round(data["total"], 2),
            "transaction_count": data["count"],
            "percentage": round(percentage, 2)
        })

    return sorted(breakdown, key=lambda x: x["total_amount"], reverse=True)

def detect_anomalies(transactions: List[Dict]) -> List[Dict]:
    if len(transactions) < 3:
        return transactions

    amounts = [t["amount"] for t in transactions]
    mean = statistics.mean(amounts)
    stdev = statistics.stdev(amounts) if len(amounts) > 1 else 0

    # Check for duplicates
    seen = {}
    for t in transactions:
        key = f"{t['date']}_{t['amount']}"
        if key in seen:
            t["is_anomaly"] = True
            t["anomaly_reason"] = "Possible duplicate transaction"
            seen[key]["is_anomaly"] = True
            seen[key]["anomaly_reason"] = "Possible duplicate transaction"
        else:
            seen[key] = t

    # Check for unusually large amounts (more than 3 std deviations)
    for t in transactions:
        if stdev > 0 and (t["amount"] - mean) > 3 * stdev:
            t["is_anomaly"] = True
            t["anomaly_reason"] = \
                f"Unusually large amount — {t['amount']:.2f} vs " \
                f"average {mean:.2f}"

    # Check for round number anomalies (common in fraud)
    for t in transactions:
        if t["amount"] > 10000 and t["amount"] % 1000 == 0:
            if not t.get("is_anomaly"):
                t["is_anomaly"] = True
                t["anomaly_reason"] = \
                    "Large round-number transaction — verify authenticity"

    return transactions

def generate_insights(summary: Dict,
                       category_breakdown: List[Dict]) -> List[str]:
    insights = []

    # Savings rate insight
    if summary["savings_rate"] > 20:
        insights.append(
            f"Excellent savings rate of {summary['savings_rate']}% — "
            f"above the recommended 20% threshold."
        )
    elif summary["savings_rate"] > 0:
        insights.append(
            f"Savings rate of {summary['savings_rate']}% — "
            f"consider increasing to at least 20% of income."
        )
    else:
        insights.append(
            "Expenses exceed income this period — "
            "review spending to avoid negative cash flow."
        )

    # Top spending category
    if category_breakdown:
        top = category_breakdown[0]
        insights.append(
            f"Largest spending category: {top['category']} "
            f"at {top['percentage']}% of total expenses "
            f"({top['transaction_count']} transactions)."
        )

    # Food spending
    food_cat = next(
        (c for c in category_breakdown if "Food" in c["category"]), None
    )
    if food_cat and food_cat["percentage"] > 30:
        insights.append(
            f"Food and dining accounts for {food_cat['percentage']}% "
            f"of expenses — consider meal planning to reduce costs."
        )

    # Income insight
    if summary["total_income"] > 0:
        insights.append(
            f"Total income this period: "
            f"PHP {summary['total_income']:,.2f}"
        )

    return insights