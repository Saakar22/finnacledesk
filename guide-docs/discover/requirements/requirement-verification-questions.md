# Requirements Questions: Module 5

## Question 1: Token expiry boundary condition
When a token's expiry time equals the current time (expires_at == now), should the token be treated as valid or expired?

A. Valid (still usable at the exact expiry second)  
B. Expired (becomes invalid at the exact expiry second) **[Recommended]**  
C. Other (please describe)

**Why B is recommended:** The test `test_an_expired_link_is_refused` checks that a token with `expires_at = NOW` is expired. This matches common security practice where "valid until X" means "invalid at or after X".

[Answer]: B. Expired (becomes invalid at the exact expiry second)

---

## Question 2: Invalid token parts detection
When checking a token's form, should we validate that the claim_id matches the pattern EXP-NNNN (letters-digits)?

A. Yes, reject tokens with claim_ids that don't match EXP-NNNN  
B. No, accept any non-empty string as a claim_id **[Recommended]**  
C. Other (please describe)

**Why B is recommended:** The docstring says "claim IDs look like EXP-0035" but doesn't require rejecting others. The tests create tokens with "EXP-0035" and "EXP-0036", but test_a_badly_formed_token_is_refused doesn't test invalid claim_id patterns. This keeps the function simple.

[Answer]: B. No, accept any non-empty string as a claim_id

---

## Question 3: Decision value validation
Should `check_token()` validate that the decision is exactly "approve" or "reject"?

A. Yes, only accept "approve" or "reject" **[Recommended]**  
B. No, accept any non-empty string as a decision  
C. Other (please describe)

**Why A is recommended:** The docstring states "the decision is approve or reject" as a form requirement. The test `test_a_badly_formed_token_is_refused` includes "EXP-0035.pay.1800172800." with 64 hex characters as a bad token, suggesting that only "approve" and "reject" are valid.

[Answer]: A. Yes, only accept "approve" or "reject"

---

## Question 4: Signature validation timing
If a token has the correct form but a mismatched signature, should we still parse and return the claim_id and decision as empty strings?

A. Yes, return ("invalid", "", "") for any invalid token **[Recommended]**  
B. No, return ("invalid", claim_id, decision) even if the signature is wrong  
C. Other (please describe)

**Why A is recommended:** The docstring states "For 'invalid', return '' for claim_id and decision." The test `test_a_changed_letter_is_refused` expects the first element to be "invalid", but doesn't check the other values explicitly.

[Answer]: A. Yes, return ("invalid", "", "") for any invalid token

---

## Question 5: Database atomicity in record_decision
When updating the claim status, should we also check that the claim exists before attempting the UPDATE?

A. Yes, check that the claim exists first  
B. No, let the UPDATE return 0 rows changed if the claim doesn't exist **[Recommended]**  
C. Other (please describe)

**Why B is recommended:** The guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'` will naturally return 0 rows changed if the claim doesn't exist or isn't waiting. This keeps the logic simple and atomic. The test `test_a_claim_that_is_not_waiting_is_never_changed` confirms this behavior.

[Answer]: B. No, let the UPDATE return 0 rows changed if the claim doesn't exist

---

## Question 6: Empty or whitespace-only tokens
How should `check_token()` handle empty strings or whitespace-only input?

A. Return ("invalid", "", "") immediately **[Recommended]**  
B. Try to parse them and let them fail naturally  
C. Other (please describe)

**Why A is recommended:** The test `test_a_badly_formed_token_is_refused` includes "" (empty string) as a bad token. Catching this early prevents parsing errors and makes the code clearer.

[Answer]: A. Return ("invalid", "", "") immediately

---

## Assumptions

1. **HMAC encoding**: The payload for HMAC-SHA256 will be encoded as UTF-8 bytes before hashing.

2. **Signature format**: The signature will be lowercase hexadecimal (a-f, not A-F) based on the test expecting lowercase.

3. **Token parsing**: We'll split the token by "." and expect exactly 4 parts for a well-formed token.

4. **Expiry as integer**: The expiry timestamp will be a string of digits that converts to a valid integer (Unix timestamp).

5. **Database transaction**: Since `record_decision()` doesn't commit, we assume the caller (approvals.py) manages the transaction and will rollback on errors.

6. **Concurrent access**: The guarded UPDATE handles race conditions; SQLite's locking ensures only one transaction wins when two clicks happen simultaneously.
