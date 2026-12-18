# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send each employee question to Google's Gemini model and return the answer with accurate token counts. Token counts tell the desk what each answer costs, which is essential for a production service.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction
The function creates a Gemini client using the API key from the environment (`os.getenv("GEMINI_API_KEY")`), then calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant `"gemini-3.5-flash-lite"`)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**How tested:** `test_it_sends_the_question_and_the_instruction` checks that the call includes the model name, the message text, and the system instruction in the config.

### FR2: Return the answer text
The function extracts the answer text from the response and returns it in a dict with key `"reply"`. If the response has no text (for example, blocked by safety filters), return `""` as the reply.

**How tested:** `test_it_returns_the_answer` checks that the reply key contains the text from the fake Gemini response.

### FR3: Return the real token counts
The function reads `prompt_token_count`, `candidates_token_count`, and `total_token_count` from `response.usage_metadata` and returns them in the dict under `"usage_metadata"` with keys `"input_tokens"`, `"output_tokens"`, `"total_tokens"`. These numbers come directly from Gemini's response—never estimated or invented—because LangSmith uses them to calculate the cost of each call.

**How tested:** `test_it_returns_the_real_token_counts` checks that the returned usage_metadata has exactly the counts from the fake response's usage_metadata.

### FR4: Return the duration
The function measures the total wall-clock time from the start of the function to the return, including any retry waits, and returns it in seconds as `"duration"` in the dict.

**How tested:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR5: Retry failed calls up to 3 attempts
If `generate_content()` raises any exception, the function waits a short time and tries again. It makes at most 3 attempts in all, waiting longer each time (exponential backoff: for example, tenacity's `wait_exponential(multiplier=1, min=1, max=4)`). If a call succeeds, return immediately. This handles transient issues like network timeouts or Gemini overload (503 errors).

**How tested:** `test_a_failure_is_retried` checks that after one failure, a second attempt is made and succeeds (2 calls in the fake client's log).

### FR6: Raise GeminiAPIError after 3 failures
If all 3 attempts fail, the function raises `GeminiAPIError` with a short generic message like `"Failed to reach Gemini after 3 attempts"`. The message does not include API keys, error details that might leak keys, or any sensitive data.

**How tested:** `test_it_gives_up_after_three_attempts` checks that after 3 failures, `GeminiAPIError` is raised and exactly 3 calls were made.

## Guardrails

### G1: API key stays in .env
The API key is read from the environment using `os.getenv("GEMINI_API_KEY")` and is never printed to the console, logged, or written to any file. This prevents accidental exposure in logs, commits, or terminal output.

**How enforced:** Use `os.getenv()` only. No print, no logger.info with the key, no writing it to a file. The finish stage will check staged files with `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to confirm no keys are in code.

### G2: The @traceable decorator and library versions stay unchanged
The given `@traceable` line above `call_gemini()` and the library versions in `pyproject.toml` are not modified. This ensures LangSmith tracing works correctly and dependency versions remain as specified for the course.

**How enforced:** Read the file first, modify only the function body (the part that raises `NotImplementedError`), leave everything else untouched.

### G3: Locked test file is not changed
`tests/test_module1.py` is locked and must not be modified. Any extra tests go in a new file.

**How enforced:** The workflow rules forbid changing locked tests. If I want additional tests, I create a new test file.

## Success Criteria Summary
1. `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real token counts > 0
3. `uv run check.py` - all checks PASS
