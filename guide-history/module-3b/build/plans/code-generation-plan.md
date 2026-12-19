# Module 3b: Code Generation Plan

## Step 1: Implement guard.py refusal_for() function
- [x] Import `re` for regex pattern matching
- [x] Define the staff ID pattern: `r'\bE\d{3}\b'` with `re.IGNORECASE` flag (matches E012, e012, etc., with word boundaries to avoid partial matches)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Normalize both the found IDs and the asker_id to uppercase for case-insensitive comparison
- [x] Check if any found ID does not equal the asker's normalized ID
- [x] If a non-matching ID is found, return `{"title": "Access Denied", "reason": "You can only access your own expense data."}`
- [x] If no non-matching IDs are found, return `None`

## Step 2: Implement agent.py answer() function - Imports and state definition
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Import the helper functions from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import `time` for timing tool calls
- [x] Define `AgentState` as a TypedDict with keys: `conversation` (list), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `session` (ClientSession), `asker_id` (str)

## Step 3: Implement the model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Get tools with `await list_tools(state["session"])`
- [x] Call the model with `await call_model(state["conversation"], tools)`
- [x] Increment `ai_calls` by 1
- [x] Accumulate tokens: add result's `usage_metadata` to `input_tokens`, `output_tokens`, `total_tokens`
- [x] Append the model's Content object to the conversation: `state["conversation"].append(result["content"])`
- [x] If the result has text, update `state["reply"]` to that text
- [x] Append an AI step to `state["steps"]` using `ai_step(state["ai_calls"], result)`
- [x] Return the updated state

## Step 4: Implement the tool_step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the last message from the conversation (the model's most recent reply)
- [x] Extract tool_calls from that message's parts (filter for parts with function_call)
- [x] For each tool call:
  - [x] Record the start time with `time.time()`
  - [x] Try to call the tool with `await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - [x] If it succeeds, store the result; if it raises an exception, store the exception
  - [x] Calculate elapsed time
  - [x] Append a tool step to `state["steps"]` using `tool_step(call.name, result, elapsed)`
  - [x] Append the tool result to `state["tool_results"]` as `{"name": call.name, "data": result}`
  - [x] Build a list of (call, result) tuples
- [x] After all tools are called, append the tool_reply message to the conversation using `tool_reply(calls_and_results)`
- [x] Return the updated state

## Step 5: Implement the routing function
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: if true, return `END`
- [x] Get the last message from the conversation
- [x] Check if any parts have a function_call: if true, return `"tools"`
- [x] Otherwise return `END`

## Step 6: Build and run the graph
- [x] Create a `StateGraph` with `AgentState` as the state type
- [x] Add the `model_step` node with `graph.add_node("model", model_step)`
- [x] Add the `tool_step` node with `graph.add_node("tools", tool_step)`
- [x] Add a conditional edge from "model" using `graph.add_conditional_edges("model", route_after_model)`
- [x] Add an unconditional edge from "tools" to "model" with `graph.add_edge("tools", "model")`
- [x] Set the entry point with `graph.set_entry_point("model")`
- [x] Compile the graph with `app = graph.compile()`
- [x] Create the initial state: conversation with the user's message, empty reply/steps/tool_results, zero counters, pass through session and asker_id
- [x] Invoke the graph with `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with the required keys from the final state: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Step 7: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py` and verify all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool call
- [x] Run `uv run check.py` and verify all checks pass

## Step 8: Fix any issues found in testing
- [x] No issues found - all tests pass on first run after fixing the name collision
