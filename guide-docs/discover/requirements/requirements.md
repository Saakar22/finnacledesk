# Module 3a: Requirements

## Goal

Add a secure tool, `get_my_expense_claims`, to the MCP server that returns an employee's own expense claims and nothing else. The tool enforces data privacy: an employee sees only their own claims, with the asker's identity coming from the system (not from the AI model).

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns a JSON array of expense claims belonging to the employee whose ID is in the request's `_meta.asker_id`. Each claim includes these fields:
- `claim_id` (string, for example "EXP-0031")
- `employee_id` (string, for example "E012")
- `expense_date` (string, YYYY-MM-DD format)
- `vendor` (string)
- `category` (string, for example "meal" or "local_conveyance")
- `amount` (number, in rupees)
- `status` (string, for example "approved" or "pending")
- `submitted_on` (string, YYYY-MM-DD format)

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes, showing employee E017 gets only claim EXP-0033.

### FR2: Sort claims newest first
When an employee has multiple claims, they come back sorted by submission date (`submitted_on`), most recent first.

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes, showing E012's claims as [EXP-0031, EXP-0027], which were submitted 2026-12-02 and 2026-11-21.

### FR3: Return empty array when no claims exist
If the asker has no claims, or is not in the employee list, return an empty JSON array `[]`, not an error.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes, calling with asker "E999" and getting back `[]`.

### FR4: No inputs
The tool accepts no arguments, so the AI model has no way to request another employee's data. Input validation is enforced by a Pydantic model with no fields.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes, confirming the tool's input schema has no properties.

## Guardrails

### G1: Asker identity from the system only
The tool reads `asker_id` from `ctx.request_context.meta` (set by the desk in `mcp_runtime.py`), never from tool arguments. The meta is an object; read it with `getattr(ctx.request_context.meta, "asker_id", None)`.

**Enforcement:** The tool has no input parameters. The code uses `asker_id_from(ctx)` to get the asker, and raises an error if it's missing.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, confirming a call with no `_meta.asker_id` returns an error saying the asker is missing.

### G2: No logging to standard output
The MCP server uses standard output for its protocol. Any print or logging to stdout breaks the connection. All diagnostic output must go to standard error via Python's `logging` module.

**Enforcement:** The code uses `logger.info()` or `logger.error()` only, never `print()`.

**Test:** `uv run tools_check.py --as E017` runs successfully (if stdout were broken, the MCP connection would fail and the script would crash).

### G3: No cross-employee data leakage
The filter logic ensures that only rows where `employee_id` matches the asker's ID are returned. No claim from another employee can appear in the result.

**Enforcement:** The code filters the CSV with `if row["employee_id"] == asker_id` before adding to the result list.

**Test:** `uv run tools_check.py --as E012` and `--as E017` each return only that employee's claims, confirmed by checking the claim IDs in the output.

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Returns asker's claims with correct fields | `pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` | All 8 fields present, expense_date as "2026-12-07" |
| FR2: Sorted newest first | `pytest tests/test_module3a.py::test_claims_come_newest_first` | E012 gets [EXP-0031, EXP-0027] |
| FR3: Empty array when no claims | `pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` | E999 gets `[]` |
| FR4: No inputs | `pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` | inputSchema has no properties |
| G1: Asker from system | `pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` | Error with "asker" in message |
| G2: No stdout logging | `uv run tools_check.py --as E017` | Script completes, lists EXP-0033 |
| G3: No cross-employee leak | `uv run tools_check.py --as E012` and `--as E017` | Each sees only their own claims |
| All requirements | `uv run check.py` | All checks PASS |
