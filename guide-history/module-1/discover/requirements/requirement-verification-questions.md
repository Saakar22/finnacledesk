# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on different error types
When calling Gemini, different errors can occur (network timeout, 503 overload, authentication error, invalid request). Should all errors trigger a retry, or only transient ones like network issues and 503?

**Options:**
- A. Retry all errors (recommended) - Simpler, and the tests expect this
- B. Retry only network and 503 errors - More precise, but requires error classification
- C. Retry only errors with specific status codes - Requires parsing error details
- D. Other (please describe)

**Recommendation:** A - The tests use generic `RuntimeError`, so the simplest approach is to retry any exception from `generate_content()` up to 3 times. After 3 failures, raise `GeminiAPIError`.

[Answer]: A. Retry all errors (recommended) - Simpler, and the tests expect this

---

## Question 2: What to do when Gemini returns no text
Sometimes Gemini returns a response with empty text (maybe blocked by safety filters or the model chose not to answer). Should we treat this as an error and retry, or return an empty reply?

**Options:**
- A. Return empty string "" as the reply (recommended) - The docstring says `reply: the answer's text ("" if there is none)`
- B. Raise GeminiAPIError - Treats empty response as a failure
- C. Retry the call - Assumes it's a temporary issue
- D. Other (please describe)

**Recommendation:** A - The docstring explicitly says to return `""` if there is no text. The handler can decide how to present that to the user.

[Answer]: A. Return empty string "" as the reply (recommended) - The docstring says `reply: the answer's text ("" if there is none)`

---

## Question 3: Timing measurement across retries
The function must return `duration: the seconds the call took, including any retries`. Should this be the total wall-clock time (including all retry waits), or only the sum of actual API call times?

**Options:**
- A. Total wall-clock time from start to finish (recommended) - Includes retry waits, shows real user-experienced delay
- B. Sum of actual API call times only - Excludes wait time between retries
- C. Time of the successful call only - Ignores failed attempts
- D. Other (please describe)

**Recommendation:** A - "including any retries" means the whole operation from the student's perspective, including waits.

[Answer]: A. Total wall-clock time from start to finish (recommended) - Includes retry waits, shows real user-experienced delay

---

## Question 4: GeminiAPIError message content
When all 3 retry attempts fail, we raise `GeminiAPIError` with "a short message". What should that message contain?

**Options:**
- A. Generic message like "Failed after 3 attempts" (recommended) - Safe, never leaks keys or sensitive data
- B. Include the last error's message - More helpful for debugging, but might contain sensitive info
- C. Include retry count and error type - Balance of safety and detail
- D. Other (please describe)

**Recommendation:** A - The module rules say "Keys stay in `.env`" and to never log or print keys. A generic message is safest.

[Answer]:  A — Raise GeminiAPIError with a generic message such as Failed to reach Gemini after 3 attempts.

---

## Assumptions

1. **Library versions are correct**: The module says to trust `pyproject.toml` versions unless I check PyPI. I'll use them as given.

2. **Token counts are always present**: I assume `response.usage_metadata` always has `prompt_token_count`, `candidates_token_count`, and `total_token_count`. If Gemini's API changes, we'd need error handling here.

3. **System instruction is always a string**: The function signature shows `system_instruction: str`, so I'll pass it directly to `GenerateContentConfig`.

4. **The @traceable decorator stays untouched**: It's given, so I won't modify its parameters or position.

5. **One message at a time**: Module 1 sends only the current message (no history), as confirmed in `handler.py` comment "Module 1: current message only, history unused".

---

Please fill in `[Answer]:` for each question, or type "use recommendations" to proceed with options A for all.
