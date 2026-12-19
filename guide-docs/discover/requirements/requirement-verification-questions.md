# Module 3a: Requirements Verification Questions

## Questions

### 1. How should the tool respond when an employee has no expense claims yet?

**Options:**
- A. Return an empty JSON array `[]`
- B. Return an error message saying "No claims found"
- C. Return `null`
- D. Other (please describe)

**Recommended:** A — an empty array is consistent with "a list of claims" and easier for the agent to handle than checking for errors.

**Why:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list when calling with employee ID "E999". This matches how most list-returning tools work: no results is still a valid result, not an error.

[Answer]: A. Return an empty JSON array `[]`

---

### 2. When reading the expense_claims.csv file, how should the tool handle the path?

**Options:**
- A. Use a relative path from the server's working directory (data/expense_claims.csv)
- B. Use an absolute path built from __file__ or Path(__file__)
- C. Use a path from an environment variable
- D. Other (please describe)

**Recommended:** A — the MCP server's working directory is set to PROJECT_FOLDER in mcp_runtime.py (line 36: `cwd=str(PROJECT_FOLDER)`), so relative paths work and are simpler.

**Why:** The server already runs with the project folder as its working directory, so "data/expense_claims.csv" will resolve correctly without calculating absolute paths.

[Answer]: A. Use a relative path from the server's working directory (data/expense_claims.csv)

---

### 3. What fields from the CSV should the tool include in each claim's JSON?

**Options:**
- A. All fields from the CSV exactly as they are
- B. All fields except decided_by (which may be empty and is internal)
- C. Only the fields the tests check: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on
- D. Other (please describe)

**Recommended:** C — the test `test_each_claim_has_the_described_fields` checks exactly these eight fields. Including extra fields that aren't documented could confuse the AI model.

**Why:** The tool's description must tell the model what fields to expect. If we return fields we don't describe, the model might not use them correctly. If we describe fields we don't return, the model will expect data that isn't there.

[Answer]: C. Only the fields the tests check: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on

---

### 4. How should the tool sort claims when an employee has multiple?

**Options:**
- A. Sort by submitted_on date, newest first (most recent submission at the top)
- B. Sort by expense_date, newest first (most recent expense at the top)
- C. Keep the CSV's original order
- D. Other (please describe)

**Recommended:** A — the test `test_claims_come_newest_first` checks that E012's claims come back as EXP-0031 then EXP-0027. Looking at the data, EXP-0031 was submitted on 2026-12-02 and EXP-0027 on 2026-11-21, so they're ordered by submitted_on, newest first.

**Why:** Submission date is usually more relevant than expense date when viewing a list of claims: an employee wants to see their most recently submitted claims first.

[Answer]: A. Sort by submitted_on date, newest first (most recent submission at the top)

---

### 5. Should the tool validate that the asker_id looks like an employee ID (starts with 'E')?

**Options:**
- A. Yes, raise an error if it doesn't match the expected format
- B. No, just check if it's present; any string is acceptable
- C. Check the format only if it's provided
- D. Other (please describe)

**Recommended:** B — if asker_id is present, use it to filter; if absent, raise an error. The format check would add complexity for little benefit, since the desk controls this value, not users.

**Why:** The test `test_a_call_with_no_asker_is_refused` only checks that a missing asker causes an error. It doesn't check format validation. The desk puts employee IDs in asker_id, so malformed values shouldn't appear in normal use.

[Answer]: B. No, just check if it's present; any string is acceptable

---

## Assumptions

1. **CSV format is clean:** The expense_claims.csv file has a header row and consistent columns with no special quoting or escaping needs. I'll use Python's standard `csv.DictReader` to parse it.

2. **Date and amount formats are already correct:** The CSV has dates as YYYY-MM-DD strings and amounts as numeric strings (or numbers), so I can return them as-is without reformatting.

3. **Status values are lowercase:** The CSV shows status as "approved" and "pending" in lowercase, so the tool will return them that way.

4. **The tool runs synchronously:** Like `search_handbook`, this tool is a regular function (not async), and reads a local file, so it needs no async/await.

5. **Error messages go to standard error:** Following the existing pattern in server.py, I'll use `logger.info()` or `logger.error()` for any diagnostic output, never `print()`.
