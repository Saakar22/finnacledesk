# Module 4: Execution Plan

## Files to change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises `NotImplementedError`).

**Why:** This is the single deliverable for the module. All the decision logic lives here.

**Changes:**
- Add a helper function `_normalize_vendor(vendor: str) -> str` above `decide_claim()` to handle vendor normalization (lowercase, trim, collapse spaces). This keeps the duplicate-checking logic clean and testable on its own.
- Parse `claim["expense_date"]` from string to `datetime.date`.
- Build the duplicate-detection set from `earlier_claims`: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`.
- Apply the three rules in order, building the `checks` list as we go.
- Decide the final outcome based on which rules passed or failed.
- Return `{"decision": ..., "decided_by": ..., "checks": [...]}`.

## Tests to write

**None.** The locked tests in `tests/test_module4.py` cover all the requirements. If I want to add extra tests (for example, for the `_normalize_vendor()` helper), I'll create `tests/test_claim_rules_extra.py`.

## What I will not do

- **I will not change the given files:** `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py`, or any other module.
- **I will not modify the locked test file:** `tests/test_module4.py` stays as-is.
- **I will not add logging, file I/O, or database calls** inside `decide_claim()`. It stays pure.
- **I will not build extra features** beyond the three rules (for example, additional validation, caching, or rule configuration). The module scope is `decide_claim()` only.

## Order of work

1. Write the `_normalize_vendor()` helper function.
2. Implement the `decide_claim()` function:
   - Parse the expense date.
   - Build the duplicate set.
   - Check FIN-001 (meal limit).
   - Check FIN-003 (deadline).
   - Check FIN-008 (duplicate).
   - Decide the final outcome.
   - Return the result dict.
3. Run `uv run pytest tests/test_module4.py` to verify all tests pass.
4. Run `uv run pytest` to ensure earlier modules' tests still pass.
5. Run the integration check: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`.
6. Run `uv run check.py` to verify code quality.

## Estimation

This is one small function (about 60-80 lines including comments and the helper). The logic is straightforward: three rules, each with a clear pass/fail condition. Expected completion: one iteration.
