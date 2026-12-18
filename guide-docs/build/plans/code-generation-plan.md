# Code Generation Plan - Module 1: The Gemini Call

## File: `gemini_client.py`

### Step 1: Create the retry wrapper function
- [x] Define an internal function `_call_with_retry()` that will be decorated with tenacity's `@retry`
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator
- [x] This function takes `client` and makes the actual `generate_content()` call
- [x] Return the response object from Gemini

**Why**: Separating the retry logic into a decorated function keeps the main function clean and makes the retry behavior explicit. The exponential backoff means: 1st retry waits ~1 second, 2nd retry waits ~2 seconds, 3rd attempt waits up to 4 seconds.

### Step 2: Record start time
- [x] At the very beginning of `call_gemini()`, capture `start_time = time.time()`

**Why**: We need to measure the total duration including all retry attempts and waits, so we start the timer before anything else.

### Step 3: Create the Gemini client
- [x] Create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`

**Why**: The Client object authenticates with Gemini using the API key from the environment. Each call to `call_gemini()` creates a fresh client.

### Step 4: Call Gemini with retry logic
- [x] Wrap the retry call in a try-except block
- [x] In the try block, call `response = _call_with_retry(client)` (the internal function from Step 1)
- [x] The internal function calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] In the except block, catch all exceptions and raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`

**Why**: The tenacity decorator will retry on any exception. If all 3 attempts fail, tenacity lets the exception propagate, and we catch it to raise our custom `GeminiAPIError` that the handler knows how to present to the user.

### Step 5: Extract the response text
- [x] Get the reply text with `reply = response.text if hasattr(response, 'text') else ""`
- [x] Or use `getattr(response, 'text', "")` as a safer alternative

**Why**: Sometimes Gemini returns no text (safety filters, refusal, etc.). The docstring says to return `""` in that case, so we use a safe accessor that defaults to empty string.

### Step 6: Extract token counts from usage_metadata
- [x] Read `response.usage_metadata`
- [x] Create the usage dict: `{"input_tokens": response.usage_metadata.prompt_token_count, "output_tokens": response.usage_metadata.candidates_token_count, "total_tokens": response.usage_metadata.total_token_count}`

**Why**: LangSmith reads these exact counts to calculate cost. We get them directly from Gemini's response—never estimated or made up.

### Step 7: Calculate total duration
- [x] Calculate `duration = time.time() - start_time`

**Why**: This gives us the wall-clock seconds from function entry to this point, including all API calls and retry waits.

### Step 8: Return the result dict
- [x] Return a dict with three keys: `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

**Why**: This matches the contract in the docstring and what the tests expect.

## Implementation Notes

**Ordering matters:** Start time must be captured first (Step 2), duration calculated last (Step 7).

**The @traceable decorator:** Already on the function signature in the given code—don't add another one, don't remove it, don't modify its parameters. It automatically wraps our function and sends the returned `usage_metadata` to LangSmith.

**Error handling:** Only one try-except at the retry level (Step 4). We catch everything because tenacity will have already tried 3 times. No need for additional error handling around individual steps—if token counts are missing, let it fail naturally; that would indicate a Gemini API change that needs investigation.

**Testing strategy:** After implementing, run pytest first (fake Gemini, fast feedback), then ask.py (real Gemini, confirms API integration), then check.py (full system validation).
