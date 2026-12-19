# Module 4: Requirements for decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or sent to manager review, using three finance rules in plain Python. The function must be pure (no AI, no files, no database, no clock) so it's easy to test and impossible to fool with manipulated receipt text.

## Functional Requirements

### FR1: Apply FIN-001 (meal limit by grade)
The claim amount must be at or under the meal limit for the employee's grade (₹1500 for grade 1, ₹2000 for grade 2, ₹2500 for grade 3). Claims exactly at the limit pass. If the employee's grade is empty, unknown, or not in the rule card, the check fails and the claim goes to manager review (not to approval).

**How tested:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: Apply FIN-003 (30-day deadline)
The expense must be at most 30 days old. If `(today - expense_date).days <= 30`, the check passes. If 31 or more days, the check fails and the claim is refused with `decided_by = "FIN-003"`. Dates must be compared as `datetime.date` objects, never as text.

**How tested:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: Apply FIN-008 (duplicate detection)
Build a set of (normalized_vendor, expense_date) pairs once from `earlier_claims`. Normalize vendors by converting to lowercase, trimming leading/trailing spaces, and collapsing runs of internal spaces to one space. If the current claim's (normalized_vendor, expense_date) is in the set, the check fails and the claim is refused with `decided_by = "FIN-008"`. Each duplicate check is then a single set lookup, O(1), no matter how many earlier claims exist.

**How tested:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR4: Decide the final outcome
Check the three rules in order: FIN-001, FIN-003, FIN-008. The final decision follows this logic:
- If FIN-008 fails (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- Else if FIN-003 fails (deadline), return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- Else if FIN-001 fails (over limit or no known limit), return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
- Else if all three pass, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`

The rule that causes refusal is the last one that fails. If a claim is both past the deadline and a duplicate, FIN-008 wins because it's checked last.

**How tested:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`.

### FR5: Return detailed checks
The returned dict includes a `checks` list with one dict per rule, in order: FIN-001, FIN-003, FIN-008. Each check has:
- `rule_id`: the rule identifier (e.g. "FIN-001")
- `name`: a short description (e.g. "Meal limit for grade")
- `checked`: what was compared (e.g. "₹2501 against limit of ₹2500 for grade 3")
- `passed`: boolean, True if the check passed

**How tested:** `test_each_check_says_what_was_compared`, all tests that inspect `result["checks"]`.

## Guardrails

**G1: Anything not clearly fine goes to manager review, never approval.**
If the employee's grade is missing, empty, or not in the meal_limit dict, the claim must not be approved. It goes to manager_review. This prevents silent failures where unknown grades get auto-approved.

**How enforced:** When `claim["grade"]` is not a key in `rules["meal_limit"]`, set `passed = False` for FIN-001 and ensure the final decision is "manager_review" (or "refused" if another rule fails).

**G2: Refuse only when a rule explicitly fails.**
"refused" is returned only for FIN-003 (deadline) or FIN-008 (duplicate). FIN-001 failures (over limit, unknown grade) go to "manager_review", not "refused". This ensures human review for financial boundary cases.

**How enforced:** Check the final decision logic: FIN-001 failure alone results in "manager_review"; only FIN-003 or FIN-008 failure results in "refused".

**G3: The function is pure.**
No AI call, no file read, no database query, no system clock inside `decide_claim()`. All inputs arrive as arguments. This makes the function deterministic, testable with no setup, and immune to external manipulation.

**How enforced:** Code review and test inspection. The locked tests in `test_module4.py` call `decide_claim()` directly with no key, no files, no database connection.

**G4: Date comparison is type-safe.**
Dates are compared as `datetime.date` objects, not strings. String comparison of ISO dates can work but is fragile (relies on format consistency). Using date objects ensures correct arithmetic and clear intent.

**How enforced:** Parse `claim["expense_date"]` to `datetime.date`, then compute `(today - expense_date).days`.
