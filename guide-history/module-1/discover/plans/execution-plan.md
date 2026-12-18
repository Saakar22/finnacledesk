# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` function (currently raises `NotImplementedError`).

**What stays:** The imports, `MODEL_NAME` constant, `GeminiAPIError` class definition, the `@traceable` decorator line, and the function signature remain unchanged.

**Implementation approach:**
1. Record start time for duration measurement
2. Create Gemini client with API key from environment
3. Wrap the generate_content call in a retry decorator (tenacity) with 3 attempts and exponential backoff
4. Extract text, token counts from response.usage_metadata
5. Calculate total duration
6. Return dict with reply, usage_metadata, duration

## Tests to Run

### Unit tests (fake Gemini, no API key needed)
- `uv run pytest tests/test_module1.py` - Runs 6 tests with fake Gemini client:
  - `test_it_returns_the_answer` - Checks reply text is returned
  - `test_it_returns_the_real_token_counts` - Checks token counts match response
  - `test_it_sends_the_question_and_the_instruction` - Checks call parameters
  - `test_it_reports_how_long_the_call_took` - Checks duration is present
  - `test_a_failure_is_retried` - Checks retry on failure (2 calls)
  - `test_it_gives_up_after_three_attempts` - Checks max 3 attempts then error
  - `test_live_gemini_answers` - Skipped unless RUN_LIVE=1

### Integration tests (real Gemini, API key required)
- `uv run ask.py "What is FinnacleDesk?" --as E012` - Tests the full path: CLI → handler → call_gemini → Gemini API → response with real token counts

### Validation script
- `uv run check.py` - Runs 7 checks including:
  - Environment settings (API keys present)
  - Chat page loads
  - Employees endpoint works
  - Chat endpoint works (POST /api/chat)
  - Gemini API responds
  - LangSmith tracing configured
  - Handler function returns reply

## What We Will NOT Do

**No modifications to:**
- `handler.py` - Already handles GeminiAPIError correctly
- `main.py` - Server setup is complete
- `ask.py` - CLI tool is complete
- `check.py` - Validation script is complete
- `ui/` folder - Frontend is complete
- `tests/test_module1.py` - Locked test file
- `pyproject.toml` - Library versions stay as given
- `.env` file - Never opened or modified

**No new features:**
- No conversation history (that's Module 3)
- No image support (not in this module)
- No streaming responses (not in this module)
- No custom error classification (retry all errors)
- No logging of API responses (guardrail G1: no key exposure)

**No extra test files in this module** - The existing tests cover all requirements completely.

## Work Estimate
One unit of work: Fill the body of one function (`call_gemini`) with approximately 20-30 lines of code.
