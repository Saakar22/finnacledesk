"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name for duplicate detection.
    
    Converts to lowercase, trims leading/trailing spaces, and collapses runs of
    internal spaces to a single space. For example, "Cafe  Aroma " becomes "cafe aroma".
    """
    return re.sub(r"\s+", " ", (vendor or "").strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Parse inputs
    expense_date = date.fromisoformat(claim["expense_date"])
    grade = claim["grade"]
    amount = float(claim["amount"])
    checks = []
    
    # Build duplicate-detection set (normalized vendor, date)
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    current_vendor_norm = _normalize_vendor(claim["vendor"])
    
    # FIN-001: Meal limit check
    limit = rules["meal_limit"].get(grade)
    if limit is None:
        # Grade not in the rule card: can't approve
        fin001_passed = False
        checked_001 = f"grade '{grade}' has no known meal limit"
    else:
        fin001_passed = (amount <= limit)
        checked_001 = f"₹{amount:,.2f} against limit of ₹{limit:,.2f} for grade {grade}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_001,
        "passed": fin001_passed,
    })
    
    # FIN-003: Deadline check
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = (age_days <= max_age)
    checked_003 = f"expense date {expense_date} is {age_days} days old (limit: {max_age} days)"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": checked_003,
        "passed": fin003_passed,
    })
    
    # FIN-008: Duplicate check
    is_duplicate = (current_vendor_norm, claim["expense_date"]) in earlier_set
    fin008_passed = not is_duplicate
    if is_duplicate:
        checked_008 = f"duplicate: vendor '{claim['vendor']}' (normalized: '{current_vendor_norm}') on {claim['expense_date']}"
    else:
        checked_008 = f"vendor '{claim['vendor']}' on {claim['expense_date']} is not a duplicate"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": checked_008,
        "passed": fin008_passed,
    })
    
    # Decide final outcome
    # Refusals: FIN-008 (duplicate) or FIN-003 (deadline). Last failure wins.
    # Manager review: FIN-001 failure (over limit or unknown grade)
    # Approved: all three pass
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
