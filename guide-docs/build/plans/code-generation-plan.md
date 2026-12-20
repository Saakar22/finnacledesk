# Code Generation Plan: Module 5

## Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`

## Step 2: Implement `sign()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC-SHA256 hash using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hex digest as lowercase hexadecimal string using `.hexdigest()`

## Step 3: Implement `make_token()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

## Step 4: Implement `check_token()` function - form validation
- [x] Remove the `raise NotImplementedError` line
- [x] Strip whitespace from the token and check if empty; if so, return `("invalid", "", "")`
- [x] Split the token by "." and check if it has exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Assign the four parts to variables: `claim_id`, `decision`, `expires_at_str`, `provided_signature`

## Step 5: Implement `check_token()` function - parts validation
- [x] Check if decision is "approve" or "reject"; if not, return `("invalid", "", "")`
- [x] Check if expires_at_str contains only digits; if not, return `("invalid", "", "")`
- [x] Check if provided_signature is exactly 64 characters of lowercase hex (0-9a-f); if not, return `("invalid", "", "")`
- [x] Convert expires_at_str to integer (this won't fail due to previous check)

## Step 6: Implement `check_token()` function - signature verification
- [x] Build the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at_str}"`
- [x] Compute the expected signature: `computed_signature = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(computed_signature, provided_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 7: Implement `check_token()` function - expiry check
- [x] Check if `now >= expires_at` (note: at or after means expired)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

## Step 8: Implement `record_decision()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor from the execute result
- [x] Return `cursor.rowcount == 1` (True if exactly one row was updated)

## Step 9: Run tests
- [x] Run `uv run pytest tests/test_module5.py -v` to test the four functions
- [x] Fix any failing tests
- [x] Run `uv run pytest` to verify all earlier module tests still pass

## Step 10: Run quality and integration checks
- [x] Run `uv run check.py` to verify code quality
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Run `uv run approvals.py decide "<approve_link>"` to test decision recording
- [x] Run the same decide command again to verify "already recorded" message
