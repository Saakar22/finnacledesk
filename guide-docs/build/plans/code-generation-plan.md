# Module 3a: Code Generation Plan

## Steps

### 1. Add the Pydantic input model
- [x] Add `GetMyExpenseClaimsInput` class below the existing `SearchHandbookInput` class
- [x] Make it inherit from `BaseModel` (already imported)
- [x] Give it a docstring: "The checked input of get_my_expense_claims."
- [x] Add `pass` as the body (no fields)

**Why:** This enforces that the tool takes no arguments. When FastMCP registers the tool, it uses this model's schema to tell the AI model what inputs are allowed. An empty model means no inputs.

### 2. Add the CSV loading helper function
- [x] Add `_load_expense_claims(asker_id: str) -> list[dict]` function
- [x] Import `csv` at the top of the file
- [x] Open `data/expense_claims.csv` with context manager
- [x] Use `csv.DictReader` to read rows
- [x] Filter: keep only rows where `row["employee_id"] == asker_id`
- [x] For each matching row, build a dict with the 8 required fields
- [x] Convert `amount` from string to int: `int(row["amount"])`
- [x] Sort the result list by `submitted_on` date, newest first: `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`
- [x] Return the list

**Why:** Separating this logic from the tool function makes it testable on its own. The sorting by date string works because YYYY-MM-DD format sorts alphabetically in date order.

### 3. Add the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str`
- [x] Add a docstring describing what the tool returns, each field with format, and that it takes no input (write this for the AI model)
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] Check: if `not asker_id`, raise `ValueError("No asker_id in request")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Call `claims = _load_expense_claims(asker_id)`
- [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why:** The docstring is what the AI model sees, so it must describe the output format precisely. The error check satisfies the "no asker" test. Logging helps with debugging. The function returns JSON as a string, matching the pattern of `search_handbook`.

### 4. Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and confirm all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and confirm it lists EXP-0033 only
- [x] Run `uv run tools_check.py --as E012` and confirm it lists EXP-0031 and EXP-0027
- [x] Run `uv run check.py` and confirm all checks PASS

**Why:** These are the success criteria. If any fail, I'll fix the code before marking this module done.

### 5. Write test report
- [x] Create a short report quoting the real output from each test command
- [x] Confirm that each success criterion is met

**Why:** The classroom workflow requires real output, not summaries, so the student can verify the work.
