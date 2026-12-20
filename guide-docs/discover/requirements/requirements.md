# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal
Enable the manager to approve or reject expense claims through signed links that cannot be forged, and ensure only the first decision is recorded even if the manager clicks twice or two people click at the same moment.

## Functional Requirements

### FR1: Create signed approval tokens
The system creates tokens with four parts separated by dots: `claim_id.decision.expiry.signature`. The signature is HMAC-SHA256 (64 lowercase hexadecimal characters) computed over the first three parts joined by dots, using a secret key that only the desk holds.

**Test:** Call `make_token("EXP-0035", "approve", 1800172800, key)` and verify the token has four dot-separated parts and the signature matches `sign("EXP-0035.approve.1800172800", key)`.

### FR2: Validate token form and signature
A token is valid only if it has exactly four parts, the decision is "approve" or "reject", the expiry is digits, the signature is 64 hex characters, and the signature matches when recomputed. Any changed character, wrong form, or different key makes the token invalid.

**Test:** Change one character in a valid token's signature, claim_id, decision, or expiry, and verify `check_token()` returns `("invalid", "", "")`. Compare signatures with `hmac.compare_digest()` so timing doesn't reveal partial matches.

### FR3: Reject expired tokens
A token is expired if the current time is at or after the expiry timestamp. Expired tokens return `("expired", claim_id, decision)` so the system can show a helpful message.

**Test:** Create a token with `expires_at = now` and verify `check_token()` returns `("expired", ...)`. Create a token with `expires_at = now - 1` and verify it's also expired.

### FR4: Record the first decision only
When a valid, non-expired token is used, the system records the decision (approved or rejected) only if the claim's status is still `manager_review`. A second click with any token (the same decision, the opposite decision, or at the same moment) changes nothing. The function returns `True` if this was the first click, `False` otherwise.

**Test:** Call `record_decision(conn, "EXP-0035", "approved")` twice and verify the first returns `True` and sets status to `approved`, the second returns `False` and status remains `approved`.

## Guardrails

### G1: Signatures prevent forgery
Every token carries an HMAC-SHA256 signature made with a secret key (32 random bytes in `data/approval.key`). Changing any part of the token—claim ID, decision, or expiry—breaks the signature because HMAC is a keyed hash: without the key, an attacker cannot create a valid signature for altered content.

**How enforced:** `check_token()` recomputes the signature over the token's payload and compares it with `hmac.compare_digest()`. If they don't match, the function returns "invalid". The key never appears in logs, URLs, or version control.

### G2: Timing-safe signature comparison
Comparing signatures with `==` can leak information: if the comparison stops at the first wrong character, measuring how long the check takes reveals how many characters matched. `hmac.compare_digest()` takes the same time regardless of where signatures differ, so attackers learn nothing from timing.

**How enforced:** All signature comparisons use `hmac.compare_digest(computed, provided)`, never `==`. The code review and tests verify this.

### G3: Atomic "first click wins"
Two manager clicks at the same moment could both read "status = manager_review", then both try to write. One guarded UPDATE prevents this: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause makes the update conditional; SQLite's locking ensures only one transaction changes the row. The row count (0 or 1) tells the caller whether this click won.

**How enforced:** `record_decision()` runs one UPDATE with a WHERE clause that includes `status = 'manager_review'`. It returns `cursor.rowcount == 1`. No separate read-then-write; the database decides the winner.

### G4: Transactions prevent partial state
If recording the decision fails halfway (power loss, exception), the claim's status and the approval log must both revert. `record_decision()` doesn't commit; the caller (`approvals.py`) runs it inside a transaction and commits only if everything succeeds.

**How enforced:** `record_decision()` has no `conn.commit()`. The caller wraps it in `BEGIN IMMEDIATE` and `COMMIT`, with `ROLLBACK` in the exception handler. If the function raises an error or the caller's next step fails, the transaction rolls back and the database stays consistent.

## Summary
These four functions give the manager secure, single-use links to decide claims. The HMAC signature ensures links can't be forged or tampered with. The guarded UPDATE ensures only one decision is recorded, no matter how many times or how fast someone clicks. And timing-safe comparison protects against attackers learning bits of the signature by measuring how long checks take.
