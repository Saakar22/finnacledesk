# Module 4: Code Generation Plan

## Steps

### Step 1: Add the vendor normalization helper
- [x] Write `_normalize_vendor(vendor: str) -> str` function above `decide_claim()`.
- [x] Normalize: lowercase, strip leading/trailing spaces, collapse internal space runs to one space using `re.sub(r"\s+", " ", ...)`.
- [x] Add a docstring explaining the normalization rules.

**Why this comes first:** The helper is used by the duplicate-detection logic. Writing it separately makes the main function cleaner and the normalization testable on its own.

### Step 2: Set up the decide_claim() function structure
- [x] Remove the `raise NotImplementedError(...)` line.
- [x] Parse `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`.
- [x] Get the employee's grade from `claim["grade"]`.
- [x] Get the claim amount from `claim["amount"]`.
- [x] Initialize an empty `checks = []` list.

**Why:** These are the basic inputs we'll need for all three rules. Parsing the date early ensures we're working with the right type.

### Step 3: Build the duplicate-detection set
- [x] Create the set: `earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`.
- [x] Normalize the current claim's vendor: `current_vendor_norm = _normalize_vendor(claim["vendor"])`.

**Why:** Building the set once, before the checks, makes each duplicate lookup O(1). We normalize the current vendor once and reuse it.

### Step 4: Implement FIN-001 (meal limit check)
- [x] Look up the meal limit: `limit = rules["meal_limit"].get(grade)`.
- [x] If `limit is None` (grade not in the dict), set `passed = False`.
- [x] Otherwise, check `passed = (amount <= limit)`.
- [x] Build the "checked" string showing the amount, the limit, and the grade.
- [x] Append the check dict to `checks`: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": ..., "passed": ...}`.

**Why:** FIN-001 comes first. If the grade has no known limit, we can't approve, so `passed = False`. The "checked" string shows what was compared for audit purposes.

### Step 5: Implement FIN-003 (deadline check)
- [x] Calculate the age in days: `age_days = (today - expense_date).days`.
- [x] Get the max age: `max_age = rules["max_age_days"]`.
- [x] Check `passed = (age_days <= max_age)`.
- [x] Build the "checked" string showing the expense date, today's date, and the age.
- [x] Append the check dict to `checks`: `{"rule_id": "FIN-003", "name": "Expense within deadline", "checked": ..., "passed": ...}`.

**Why:** FIN-003 comes second. The comparison is straightforward: 30 days or fewer passes, 31+ fails.

### Step 6: Implement FIN-008 (duplicate check)
- [x] Check if `(current_vendor_norm, claim["expense_date"])` is in `earlier_set`.
- [x] If in the set, `passed = False`; otherwise `passed = True`.
- [x] Build the "checked" string showing the vendor (original and normalized) and the date.
- [x] Append the check dict to `checks`: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": ..., "passed": ...}`.

**Why:** FIN-008 comes last. The set lookup is O(1). If it's a duplicate, this rule fails.

### Step 7: Decide the final outcome
- [x] Get the results of each check: `fin001_passed`, `fin003_passed`, `fin008_passed`.
- [x] If `not fin008_passed`: `decision = "refused"`, `decided_by = "FIN-008"`.
- [x] Else if `not fin003_passed`: `decision = "refused"`, `decided_by = "FIN-003"`.
- [x] Else if `not fin001_passed`: `decision = "manager_review"`, `decided_by = ""`.
- [x] Else (all three passed): `decision = "approved"`, `decided_by = "AUTO-001"`.
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`.

**Why:** The order matters. If multiple rules fail, the last one (FIN-008) wins for refusal. FIN-001 failure alone goes to manager review, not refusal.

### Step 8: Run the tests
- [x] Run `uv run pytest tests/test_module4.py` and verify all tests pass.
- [x] Fix any failures and re-run.

### Step 9: Run the full test suite
- [x] Run `uv run pytest` and verify all earlier tests still pass.

### Step 10: Run the integration check
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012` to submit RC-14.
- [x] Run `uv run ask.py "Yes, file it" --as E012` to file it.
- [x] Verify the response says "Approved automatically (AUTO-001)".

### Step 11: Run the code quality check
- [x] Run `uv run check.py` and verify every line passes.
- [x] Fix any issues and re-run.

### Step 12: Write the test report
- [x] Document the test results with real quoted output from each command.
