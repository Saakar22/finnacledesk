# Module 3a: Execution Plan

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Change type:** Add code

**What I'll add:**
- A Pydantic model `GetMyExpenseClaimsInput` with no fields, to enforce that the tool takes no arguments
- A helper function `_load_expense_claims(asker_id: str) -> list[dict]` that:
  - Opens and reads `data/expense_claims.csv` with `csv.DictReader`
  - Filters rows where `employee_id` matches the `asker_id`
  - Keeps only the 8 required fields (claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on)
  - Converts amount from string to number
  - Sorts by `submitted_on` date, newest first
  - Returns the list of claim dictionaries
- The tool function `get_my_expense_claims(ctx: Context) -> str` decorated with `@mcp.tool()` that:
  - Gets the asker with `asker_id_from(ctx)`
  - Raises a ValueError if asker is None or empty, with message "No asker_id in request"
  - Calls `_load_expense_claims(asker_id)`
  - Returns the claims as JSON with `json.dumps(..., ensure_ascii=False)`
  - Logs the call to stderr with `logger.info()`

**Why these pieces:**
- The Pydantic model with no fields blocks the AI model from passing any arguments, satisfying FR4 and G1.
- The helper function separates the CSV reading and filtering logic from the MCP tool declaration, making the code easier to test and understand.
- Reading asker from `ctx` and raising an error if missing enforces G1.
- Filtering by employee_id satisfies FR1 and G3.
- Sorting by submitted_on satisfies FR2.
- Returning empty list when no matches satisfies FR3.

**Where in the file:**
After the existing `search_handbook` tool, below the comment "Module 3a: add the get_my_expense_claims tool below this line."

## Tests to Run

### During development (after each piece)
1. `uv run pytest tests/test_module3a.py::test_the_tool_exists` — confirms the tool is registered
2. `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` — confirms no input schema

### After completion
1. `uv run pytest tests/test_module3a.py` — all 7 tests
2. `uv run tools_check.py --as E017` — manual check, should list EXP-0033 only
3. `uv run tools_check.py --as E012` — manual check, should list EXP-0031 and EXP-0027
4. `uv run check.py` — the desk's full verification

## What I Will Not Do

- **Not changing any other files:** The given files (`mcp_runtime.py`, `tests/test_module3a.py`, data files) stay as they are.
- **Not adding a web interface yet:** Part 3b will build the agent that decides when to call this tool. Right now the chat page can't use it.
- **Not adding error handling for file I/O:** The CSV file is part of the project and always present during tests. If it's missing, the tool should fail loudly (Python's default behavior) rather than silently returning empty results.
- **Not validating employee ID format:** The asker_id comes from the desk's authentication system. If the desk sends a malformed ID, the tool will just filter and return empty results, which is safe.
- **Not joining with employees.csv:** The tool returns expense claims only. Employee details like name and department are not in the requirements.

## Summary

This is one unit of work: add the `get_my_expense_claims` tool to the MCP server. The tool reads a CSV, filters by asker, sorts, and returns JSON. The security design is simple: no inputs means the model can't ask for other employees' data, and reading asker from `_meta` means the model can't fake who is asking.
