# Module 3b: Execution Plan

## Files to Change

### 1. `guard.py` - Implement the guard function
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the message text (pattern: E followed by three digits, case-insensitive)
- Compare each found ID to the asker's ID (case-insensitive comparison)
- If any ID does not match the asker's own ID, return a dict with "title" and "reason"
- If no IDs are found or all match the asker's own ID, return None

### 2. `agent.py` - Implement the LangGraph agent
Fill in `answer(session, text, asker_id)`:
- Define a TypedDict for the state with keys: conversation (list of Content), reply (str), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list)
- Create a StateGraph with the state type
- Add a model_step node: call list_tools(), call call_model() with conversation and tools, append the AI step, increment ai_calls, accumulate tokens, update reply if the model gave text
- Add a tool_step node: for each tool call from the last model reply, call call_tool(), append the tool step and tool result, then append the tool_reply() message to the conversation
- Add a routing edge after model_step: if ai_calls >= MAX_AI_CALLS, return "END"; if the model requested tools, return "tools"; otherwise return "END"
- Add an unconditional edge from tool_step back to model_step
- Set model_step as the entry point
- Compile the graph and invoke it with the initial state (conversation starts with the user's message)
- Return the final state as a dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Tests to Run

After implementing both functions:
1. `uv run pytest tests/test_module3b.py` - all tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001 from the handbook
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI or tool call
5. `uv run check.py` - all checks must pass

## What This Plan Will NOT Do

- Add conversation memory or history handling (each message is independent)
- Add a mechanism to ask clarifying questions back to the user
- Add an allow-list or permissions system for cross-employee access
- Add logging, monitoring, or alerts for refused messages
- Change any of the given files (mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py)
- Add extra test files (the locked tests are sufficient for this module)

## Implementation Order

1. First, implement `guard.py` - it's simpler and has no dependencies
2. Then implement `agent.py` - it uses the given functions from model_tools.py
3. Run all tests together to verify both functions work correctly
