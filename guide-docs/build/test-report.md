# Module 3a: Test Report

## Summary
All tests pass. The `get_my_expense_claims` tool is working correctly: it returns only the asker's claims, sorted newest first, with no way for the AI model to request another employee's data.

## Success Criteria Results

### 1. `uv run pytest tests/test_module3a.py` passes

**Output:**
```
.......                                                                                  [100%]
7 passed in 17.85s
```

**Result:** ✓ PASS — All 7 tests passed.

### 2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee

**Output:**
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "submitted_on": "2026-12-08"
  }
]
```

**Result:** ✓ PASS — E017 sees only their one claim EXP-0033. No claims from other employees appear.

### 3. `uv run tools_check.py --as E012` lists only E012's claims

**Output:**
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "submitted_on": "2026-11-21"
  }
]
```

**Result:** ✓ PASS — E012 sees only their two claims (EXP-0031 and EXP-0027), sorted newest first by submission date (2026-12-02 before 2026-11-21). Both claims show employee_id "E012" only.

### 4. `uv run check.py` passes every line

**Output (summary line):**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✓ PASS — All 8 checks passed: .env settings, chat page GET, employees API GET, chat API POST, Gemini test, LangSmith config, handle() function, and handbook index.

## Code Explanation

**Why the tool enforces data privacy:**

1. **No inputs:** The Pydantic model `GetMyExpenseClaimsInput` has no fields (just `pass`). When FastMCP registers the tool, it tells the AI model the tool accepts no arguments, so the model has no way to specify which employee's data to request.

2. **Asker from system:** The function reads `asker_id` from `ctx.request_context.meta` using the existing `asker_id_from()` helper. The desk's runtime (`mcp_runtime.py`) puts the authenticated user's ID there, not the AI model. The model never sees or controls this value.

3. **Filter by employee_id:** The helper function `_load_expense_claims()` only includes rows where `row["employee_id"] == asker_id`. Even if the data file has 100 employees' claims, only the asker's claims make it into the result.

4. **Error on missing asker:** If `asker_id` is None or empty, the tool raises `ValueError("No asker_id in request")` before reading any data. This satisfies the test `test_a_call_with_no_asker_is_refused`.

**Why claims come back newest first:**

The helper sorts by `submitted_on` date with `reverse=True`. Since dates are YYYY-MM-DD strings, they sort correctly alphabetically: "2026-12-02" > "2026-11-21".

**Why the tool logs to stderr only:**

The code uses `logger.info()`, which Python's logging module directs to stderr by default. The MCP protocol uses stdout for its JSON-RPC messages, so any print or logging to stdout would corrupt the connection.
