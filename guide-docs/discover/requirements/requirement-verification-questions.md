# Module 4: Requirements Verification Questions

Please answer each question below. Mark your chosen option and fill in the `[Answer]:` line.

---

## Q1: Rule execution order and refusal priority

When a claim fails multiple rules (for example, it's both a duplicate and past the deadline), which rule's refusal should `decide_claim()` report as `decided_by`?

**Options:**
- A. FIN-008 (duplicate) always wins, because duplicates are the most serious issue
- B. FIN-003 (deadline) always wins, because time-based rules come first
- C. The first rule that fails in the order FIN-001, FIN-003, FIN-008
- D. The last rule that fails in the order FIN-001, FIN-003, FIN-008 ✓ **(Recommended)**

**Why:** The test `test_a_duplicate_wins_over_the_deadline` expects FIN-008 to be reported when both fail. Following the order FIN-001, FIN-003, FIN-008 and letting the last failure win matches this expectation.

[Answer]: D. The last rule that fails in the order FIN-001, FIN-003, FIN-008 ✓

---

## Q2: When a claim goes to manager_review

The docstring says "anything not clearly fine goes to manager_review, never to approval." Which of these should trigger manager_review?

**Options:**
- A. Only when the claim is over the meal limit
- B. When over the limit, OR when the employee's grade has no known limit
- C. When over the limit, OR when the grade has no known limit, OR when the grade field is empty or missing ✓ **(Recommended)**
- D. Other (please describe)

**Why:** The test `test_no_known_limit_for_the_grade_goes_to_the_manager` checks grade="" specifically. We should treat unknown, empty, or missing grades as "not clearly fine" and send them to manager_review.

[Answer]: C. When over the limit, OR when the grade has no known limit, OR when the grade field is empty or missing ✓

---

## Q3: Vendor normalization for duplicate detection

How should vendors be normalized when checking for duplicates?

**Options:**
- A. Exact match only (case-sensitive, all spaces kept)
- B. Case-insensitive match, but keep all spaces
- C. Case-insensitive, collapse multiple spaces to one, trim leading/trailing spaces ✓ **(Recommended)**
- D. Case-insensitive, remove all spaces entirely

**Why:** The docstring says "ignoring capitals and extra spaces". The test shows "CAFE AROMA" matching "Cafe  Aroma " (with extra internal and trailing spaces). Option C handles both: lowercase for case-insensitivity, regex to collapse runs of spaces to one, and trim ends.

[Answer]: C. Case-insensitive, collapse multiple spaces to one, trim leading/trailing spaces ✓

---

## Q4: Meal limit boundary check

When a claim's amount exactly equals the meal limit for the employee's grade, should it pass FIN-001?

**Options:**
- A. No, it should go to manager_review (limits are exclusive: only under the limit passes)
- B. Yes, at or under the limit passes ✓ **(Recommended)**

**Why:** The test `test_exactly_at_the_meal_limit_passes` expects `decide(claim(amount=2500))["decision"] == "approved"` for grade 3 (limit 2500). This confirms "at or under" (≤), not "strictly under" (<).

[Answer]: B. Yes, at or under the limit passes ✓

---

## Q5: Deadline calculation

How should the 30-day deadline be calculated?

**Options:**
- A. 30 days old passes, 31 or more days old fails ✓ **(Recommended)**
- B. Fewer than 30 days passes, 30 or more fails
- C. Use calendar math: same date one month ago is the boundary
- D. Other (please describe)

**Why:** The test `test_thirty_days_old_passes` expects expense_date "2026-11-09" to pass when today is "2026-12-09" (exactly 30 days). The test `test_thirty_one_days_old_is_refused_by_fin_003` expects "2026-11-08" to fail (31 days). So 30 passes, 31 fails: `(today - expense_date).days <= max_age_days`.

[Answer]: A. 30 days old passes, 31 or more days old fails ✓

---

## Q6: Check structure and content

What should each check in the returned `checks` list contain?

**Options:**
- A. Only rule_id and passed (true/false)
- B. rule_id, passed, and name (a short rule description)
- C. rule_id, name, checked (what was compared), and passed ✓ **(Recommended)**
- D. Other (please describe)

**Why:** The test `test_each_check_says_what_was_compared` asserts `check["checked"]` exists and is truthy, and `isinstance(check["passed"], bool)`. The docstring specifies the full shape: `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`.

[Answer]: rule_id, name, checked (what was compared), and passed ✓

---

## Assumptions

Based on the given files and tests, I am making these assumptions:

1. **Date format:** The `expense_date` field in the claim dict is a string in YYYY-MM-DD format. We'll parse it to `datetime.date` for comparison.

2. **Rules dict structure:** The `rules` parameter has the shape `{"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}`, matching the test's `RULES` constant.

3. **Earlier claims structure:** Each dict in `earlier_claims` has at least `vendor` (string) and `expense_date` (string in YYYY-MM-DD format).

4. **Return shape:** The function returns a dict with keys `decision` (string), `decided_by` (string, empty when manager_review), and `checks` (list of dicts).

5. **Decision values:** Only three valid decisions: "approved", "refused", "manager_review".

6. **Pure function:** No side effects, no I/O, deterministic output for given inputs.

Please review and provide your answers above.
