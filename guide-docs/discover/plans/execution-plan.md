# Execution Plan: Module 5

## Files to change

### `links.py` (modify)
Fill in four functions that are currently stubs:

1. **`sign(payload: str, key: bytes) -> str`**  
   Compute HMAC-SHA256 of the payload (UTF-8 encoded) with the key, return as 64 lowercase hex characters.

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**  
   Build the payload `claim_id.decision.expires_at`, call `sign()` to get the signature, return `payload.signature`.

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**  
   - Validate form: empty tokens and tokens without exactly 4 dot-separated parts return `("invalid", "", "")`
   - Validate parts: decision must be "approve" or "reject", expiry must be digits, signature must be 64 hex characters
   - Validate signature: recompute the signature over the first three parts and compare with `hmac.compare_digest()`. If mismatch, return `("invalid", "", "")`
   - Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**  
   Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. Return `cursor.rowcount == 1` (True if this was the first click).

## Tests to run

All tests are already written in the locked file `tests/test_module5.py`:

1. **`test_the_signature_is_hmac_sha256_in_hex`** - verifies `sign()` produces the correct HMAC-SHA256 hex output
2. **`test_a_good_link_works`** - verifies `make_token()` and `check_token()` for a valid token
3. **`test_a_changed_letter_is_refused`** - verifies signature validation catches tampering
4. **`test_a_link_signed_with_another_key_is_refused`** - verifies wrong keys are rejected
5. **`test_a_badly_formed_token_is_refused`** - verifies form validation
6. **`test_an_expired_link_is_refused`** - verifies expiry checking at the boundary
7. **`test_the_first_click_records_the_decision`** - verifies `record_decision()` changes the status
8. **`test_a_second_click_changes_nothing`** - verifies the second click returns False and doesn't change status
9. **`test_a_claim_that_is_not_waiting_is_never_changed`** - verifies claims not in `manager_review` are never touched

After passing the module's tests, verify that earlier modules still work by running `uv run pytest` for all tests.

Also test with the terminal commands:
- `uv run approvals.py list` to see waiting claims with links
- `uv run approvals.py decide "<link>"` to record a decision

## What we will NOT do

- **No changes to given files**: `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` stay as-is
- **No new features**: We're only filling in the four functions as specified. Features like link revocation, audit logging, or bulk approval are out of scope
- **No database schema changes**: The claims table already has the status and decided_by columns we need
- **No web UI changes**: The HTML pages in `approval_pages.py` already work with these functions

## Order of work

1. Implement `sign()` - the foundation for the other functions
2. Implement `make_token()` - builds on `sign()`
3. Implement `check_token()` - most complex, validates form and signature
4. Implement `record_decision()` - database logic, independent of token functions
5. Run tests and fix any issues
6. Run `uv run check.py` for code quality verification
